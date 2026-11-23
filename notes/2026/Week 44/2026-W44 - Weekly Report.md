---
date:
"tags:":
---
<!--
Major milestones achieved this week
Key skills learned
Primary objective for the next week
-->
This week is week 2 of sprint 3, which means by the end of this week  I need to have the basic synchronization system working. Last week I was done with connecting to NetBox API, so this week I worked on connecting to Icinga API and creating a device. I also spent some time creating a custom Ansible script for populating NetBox with some dummy data to help me simulate an addition of a device.
Same as last week, to establish an API connection I needed to read through the official documentation. Luckly, this time I decided to check the Ansible galaxy before doing any deep research and found an official collection for Icinga. 
Then I verified that I can connect to the Icinga API from my host device. After this updated the last weeks script to also include connection to Icinga. I created requrest for creating, deleting and updating objects. In the end, I connected the two parts of the script and I had a fully working prototype of the synchronization system. For now, the system needs to be triggered manually and it pulls data from NetBox and pushes it to Icinga.
Apart from the synchronization logic, I also created a custom script for populating NetBox with dummy data. This way, I can automatically populate NetBox with some data when I decide to recreate the database. This will also help when testing the synchronization system, since I can use this script to create more data, hence simulate object creation and simulate update of object configuration. While this script isnt part of the project, it will help me a lot in development.