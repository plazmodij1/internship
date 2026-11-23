---
date:
"tags:":
---
<!--
Major milestones achieved this week
Key skills learned
Primary objective for the next week
-->
This week is week 2 of sprint 2, which means the development environment needs to be defined and created. This is what I have focused on this week.
Defining the architecture of the environment was rather easy. This is because I already decided what technologies I will use and the environment consists of four devices: NetBox, Icinga, Ansible and the test device. 
The hard part was actually getting individual containers to start and function properly. I mainly struggled with Icinga. This is because the official way of setting up Icinga involves manually writing `docker-compose.yaml` file where you need to specify different services and run some custom commands. There is another way to setup Icinga which is by using the Github repo Icinga officially recommends. The issue with this was that it is poorly written and there were a lot of things which needed improving. 
Apart from four mentioned containers, I also realised I needed another container for my reverse proxy, to keep Icinga and NetBox secure.
In the end, I managed to successfully create a working environment where I can develop and test the synchronization system. 