import os
import logging
import threading
import subprocess
from flask import Flask, request, jsonify

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format='%(message)s')

sync_lock = threading.Lock()
is_sync_running = False
is_sync_pending = False

def execute_playbook():
    #Function for executing the playbook
    try:
        logging.info("Starting NetBox to Icinga synchronization playbook...")
        playbook_path = os.getenv('ANSIBLE_PLAYBOOK_PATH')
        inventory_path = os.getenv('ANSIBLE_INVENTORY_PATH')
        
        result = subprocess.run(
            ['ansible-playbook', playbook_path, '-i', inventory_path, '-c', 'local'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            logging.info("Playbook execution completed successfully.")
        else:
            logging.error(f"Playbook execution failed with return code {result.returncode}")
            logging.error(result.stderr)
    except Exception as e:
        logging.exception(f"Exception occurred while running Ansible playbook: {str(e)}")

def playbook_worker():
    #Function for a background worker that executes the playbook
    global is_sync_running, is_sync_pending

    while True:
        execute_playbook()

        with sync_lock:
            if is_sync_pending:
                logging.info("Pending sync detected. Running playbook again to catch latest changes.")
                is_sync_pending = False
            else:
                is_sync_running = False
                break

@app.route('/webhook', methods=['POST'])
def netbox_webhook():
    global is_sync_running, is_sync_pending
    payload = request.json
    
    if not payload:
        return jsonify({"status": "error", "message": "No JSON payload received"}), 400
        F
    logging.info(f"Received NetBox webhook: event={payload.get('event')}, model={payload.get('model')}")
    
    with sync_lock:
        if not is_sync_running:
            is_sync_running = True
            thread = threading.Thread(target=playbook_worker)
            thread.daemon = True
            thread.start()
            logging.info("Scheduled synchronization playbook run.")
        else:
            is_sync_pending = True
            logging.info("Synchronization already running. Flagged for a follow-up run.")
            
    return jsonify({"status": "success", "message": "Webhook received and sync handled"}), 200

if __name__ == '__main__':
    port = 5000
    app.run(host='0.0.0.0', port=port)