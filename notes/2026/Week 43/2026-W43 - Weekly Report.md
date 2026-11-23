---
date:
"tags:":
---
<!--
Major milestones achieved this week
Key skills learned
Primary objective for the next week
-->
This week is week 1 of sprint 3, which means by the end of the sprint I need to have the basic synchronization system working. This week I focused on connecting to NetBox API and retrieving the data.
To be able to connect to the API and know how to request data, I needed to go through the official NetBox REST API documentation. Luckly, NetBox has a really good and in-depth documentation about its API and its functionality. I did some basic tests from my local machine just to make sure the API is working and that I can request the data. 
Then, I focused on writing the Ansible playbook. I looked through the ansible galaxy and found an official collection for NetBox. Using this, I don't have to write the API requests myself. This saved me a lot of time of development and troubleshooting. 
By the end of the week, I had a basic Ansible playbook which allows me to connect to NetBox API and retrieve specific device information, and also filter for specific custom flags.