import hashlib
import hmac
import logging
import os
import re
import subprocess
import threading
import time
from functools import wraps
from flask import Flask, abort, jsonify, request

app = Flask(__name__)

# Cap payload size (1 MB) to prevent memory-exhaustion DoS
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

# Unify Flask logger with Gunicorn's error logger when running under Gunicorn
gunicorn_logger = logging.getLogger("gunicorn.error")
if gunicorn_logger.handlers:
    app.logger.handlers = gunicorn_logger.handlers
    app.logger.setLevel(gunicorn_logger.level)
else:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
logger = app.logger

# Fail closed on startup if required environment variables are missing
WEBHOOK_SECRET = os.getenv("NETBOX_WEBHOOK_SECRET", "").encode("utf-8")
PLAYBOOK_PATH = os.getenv("ANSIBLE_PLAYBOOK_PATH")
INVENTORY_PATH = os.getenv("ANSIBLE_INVENTORY_PATH")
PLAYBOOK_TIMEOUT = int(os.getenv("ANSIBLE_TIMEOUT_SECONDS", "300"))

if not WEBHOOK_SECRET:
    raise RuntimeError("NETBOX_WEBHOOK_SECRET environment variable must be set.")
if not PLAYBOOK_PATH or not INVENTORY_PATH:
    raise RuntimeError("ANSIBLE_PLAYBOOK_PATH and ANSIBLE_INVENTORY_PATH must be set.")

sync_lock = threading.Lock()
is_sync_running = False
is_sync_pending = False

def get_client_ip():
    return request.headers.get("X-Forwarded-For", request.remote_addr)

def verify_netbox_signature(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        client_ip = get_client_ip()
        signature = request.headers.get("X-Hook-Signature")

        if not signature:
            logger.warning(f"[AUDIT] Rejected webhook (401) from {client_ip}: missing X-Hook-Signature header.")
            abort(401, description="Missing X-Hook-Signature header")

        raw_payload = request.get_data()
        expected_signature = hmac.new(
            key=WEBHOOK_SECRET,
            msg=raw_payload,
            digestmod=hashlib.sha512,
        ).hexdigest()

        if not hmac.compare_digest(expected_signature, signature.strip().lower()):
            logger.warning(f"[AUDIT] Rejected webhook (403) from {client_ip}: invalid X-Hook-Signature.")
            abort(403, description="Invalid webhook signature")

        return f(*args, **kwargs)

    return decorated_function


def extract_playbook_highlights(stdout_text):
    """Extract PLAY RECAP lines and any RECONCILIATION_SUMMARY line from Ansible stdout."""
    recap_lines = []
    summary_line = None

    lines = stdout_text.splitlines()
    in_recap = False

    for line in lines:
        if "RECONCILIATION_SUMMARY:" in line:
            match = re.search(r"RECONCILIATION_SUMMARY:.*", line)
            if match:
                summary_line = match.group(0).rstrip('"')

        if line.startswith("PLAY RECAP"):
            in_recap = True
            continue

        if in_recap:
            stripped = line.strip()
            if stripped:
                recap_lines.append(stripped)
            else:
                in_recap = False

    return summary_line, recap_lines


def execute_playbook():
    start_time = time.monotonic()
    try:
        logger.info("Starting NetBox to Icinga synchronization playbook...")
        result = subprocess.run(
            ["ansible-playbook", PLAYBOOK_PATH, "-i", INVENTORY_PATH, "-c", "local"],
            capture_output=True,
            text=True,
            timeout=PLAYBOOK_TIMEOUT,
        )
        elapsed = round(time.monotonic() - start_time, 2)

        if result.returncode == 0:
            summary_line, recap_lines = extract_playbook_highlights(result.stdout)
            logger.info(f"Playbook completed successfully in {elapsed}s.")
            if summary_line:
                logger.info(summary_line)
            for recap in recap_lines:
                logger.info(f"PLAY RECAP: {recap}")
        else:
            logger.error(f"Playbook execution failed (exit code {result.returncode}) after {elapsed}s.")
            if result.stdout:
                logger.error(f"--- ANSIBLE STDOUT ---\n{result.stdout.strip()}")
            if result.stderr:
                logger.error(f"--- ANSIBLE STDERR ---\n{result.stderr.strip()}")
    except subprocess.TimeoutExpired as e:
        logger.error(f"Playbook execution timed out after {PLAYBOOK_TIMEOUT}s.")
        if e.stdout:
            logger.error(f"--- PARTIAL STDOUT ---\n{e.stdout.strip()}")
    except Exception as e:
        logger.exception(f"Exception occurred while running Ansible playbook: {e}")


def playbook_worker():
    global is_sync_running, is_sync_pending

    try:
        while True:
            execute_playbook()

            with sync_lock:
                if is_sync_pending:
                    logger.info("Pending sync detected. Running playbook again to catch latest changes.")
                    is_sync_pending = False
                else:
                    is_sync_running = False
                    break
    except Exception:
        with sync_lock:
            is_sync_running = False
            is_sync_pending = False
        logger.exception("Unexpected error in playbook_worker; reset sync state.")


@app.route("/webhook", methods=["POST"])
@verify_netbox_signature
def netbox_webhook():
    global is_sync_running, is_sync_pending
    client_ip = get_client_ip()
    payload = request.get_json(silent=True)

    if not payload:
        logger.warning(f"[AUDIT] Rejected webhook (400) from {client_ip}: invalid JSON payload.")
        return jsonify({"status": "error", "message": "No valid JSON payload received"}), 400

    data = payload.get("data") or {}
    obj_name = data.get("name") or data.get("display") or data.get("id", "unknown")
    logger.info(
        f"[AUDIT] Accepted webhook from {client_ip}: "
        f"event={payload.get('event')}, model={payload.get('model')}, target={obj_name}"
    )

    with sync_lock:
        if not is_sync_running:
            is_sync_running = True
            thread = threading.Thread(target=playbook_worker, daemon=True)
            thread.start()
            logger.info("Scheduled synchronization playbook run.")
        else:
            is_sync_pending = True
            logger.info("Synchronization already running. Flagged for a follow-up run.")

    return jsonify({"status": "accepted", "message": "Webhook received and sync handled"}), 202


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)