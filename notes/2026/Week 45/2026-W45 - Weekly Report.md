---
date:
"tags:":
---
<!--
Major milestones achieved this week
Key skills learned
Primary objective for the next week
-->
This week is week 1 of sprint 4, which means by the end of this week the synchronization logic needs to be fully automated, and have a more advanced logic than the prototype. This week I focused on automating the triggering of the synchronization system. 
So initially, I planned to use NetBox webhooks just to trigger the synchronization logic, but as I was reading the official documentation, I realised that webhooks are really powerful and that they contain all the data Ansible needs. This changes the data flow of the project, because now, Ansible doesnt need to requrest anything from NetBox, it gets all the information it needs from the webhooks. 
I struggled to implement the webhooks. This is because the Ansible galaxy collection that I am using, is made for NetBox version 3.24 and I am using version 4.7. This is a problem since in version 3.5 NetBox changes how the webhooks are defined. This meant I needed to write the API request myself, and include all the parameters the API required. Thankfully, this is fully covered in the official documentation. After successfully implementing the webhook, I verified that it works by running the custom script I wrote in the last week for populating NetBox with data. 
Then I focused on writing the logic for triggering Ansible. This required me to run a Python listener on the Ansible container which would listen for webhook notifications. This was rather easy and a quick implementation. Then, I had to extract the information from the payload that NetBox sends and this is where I realised I might be going outside of the scope. 
I realised NetBox handles object creation and contact creation completely differently and the data inside of the payload is different. This meant I needed two Ansible scripts, one for object creation/modification/deletion and another for contact craeation/modification/deletion/assingment.
I started working on the script for the contact handling and this is where my work stopped for this week. I wrote a simple logic which would take the payload, extract the information from it, determine if it is a contact modification or contact assingment modification. My script would identify that it was a contact modification, but it wouldn't do anything. This is where my progress stopped. 
Next week I will present this solution to my company coach and see what he thinks of it.