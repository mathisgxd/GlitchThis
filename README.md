# GlitchThis

![GlitchThis Logo](assets/card.png)

A **Telegram RAT** to control a PC remotely  
  
## How authorizations work  
The first ever user to interact with the bot becomes its owner and has ADVANCED level  
  
Both chats and users have a **LEVEL** (or tier) and each command has a minimum required level for it to be executed.  
The levels are:  
- **UNAUTHORIZED**: Set to new chats and users and only permits chat authorization requests  
- **BASIC**: Enables most of the commands (except advanced ones)  
- **ADVANCED**: Enables advanced commands  
  
The minimum required level of a command gets confronted to the max between the requester chat level and the requester user level so that a BASIC (or higher) user can even trigger BASIC commands in UNAUTHORIZED chats while an UNAUTHORIZED user can only trigger BASIC commands in BASIC (or higher) chats.  
  
## Available commands 
**Windows commands**:   
- hide_windows (BASIC): Minimize all windows  
- show_windows (BASIC): Show all hidden windows
- close_window (BASIC): Close the top window
   
**Locker commands**:  
- lock_mouse (BASIC): Lock the mouse cursor in place
- lock_keyboard (BASIC): Lock the keyboard
  
**Shutdown commands**:  
- shutdown (BASIC): Shutdown the pc
- reboot (BASIC): Reboot the pc
- logoff (BASIC): Logoff the pc
- hibernate (BASIC): Hibernate the pc
- crash (BASIC): Crash the pc (BSOD)
  
**Program commands**:  
- notepad (BASIC): Open notepad (with optional text)
- cmd (BASIC): Execute a cmd command
- site (BASIC): Open a url or search in the browser
  
**Image commands**:  
- screenshot (BASIC): Take a screenshot
- picture (BASIC): Take a picture
  
**Other**:  
- wifi (BASIC): Get saved wifi profiles
- chromereader (BASIC): Get local chrome profiles. It uses my ChromeReader package  
- write (BASIC): Write emulating the keyboard
- shortcut (BASIC): Emulate a keyboard shortcut
- gte (BASIC): Stands for GlitchThis Executer and can be used to create and save custom scripts that trigger a series of commands (check out GTE for more)
- settings (BASIC - owner only): Access to commands, chats and users settings with the ability to change their level
  
## Media handling
When a media is sent to the bot (photo, video, voice or audio) it gets saved locally and its info is stored in the database as a Medium.  
- **photo** (BASIC)
  - open: Open the image
  - close: Close the image
  - wallpaper: Set as wallpaper
- **audio** (BASIC)
  - play: Play the audio
  - stop: Stop the audio (if playing)
- **voice** (BASIC)
  - play: Play the audio
  - stop: Stop the audio (if playing)
- **video** (BASIC)
  - open: Open the video
  - close: Close the video  

You can also give a name to a medium by writing it as its caption so that you can use it as reference, for example, I can send a photo with the caption "img" and then send the following command: "/photo img, wallpaper" to set it as the wallpaper (don't forget the comma)  
  
## GTE
GTE stands for **GlitchThis Executer** and can be used to create and save custom scripts that trigger a series of commands. The easiest way to understand it is with an example:  
  
let's say that I send a photo to the bot with the caption "img"  
and an audio with the caption "sound"  
  
then I can create a GTE file called "test" by sending this to the bot:  
```text
/gte test  
wait 3  
photo img, wallpaper  
audio sound, play  
hide_windows  
```  
This, when executed, will:  
- wait for 3 seconds  
then  
- set the previously sent "img" photo as the wallpaper
- play the previously sent "sound" audio
- and minimize all windows  
all 3 at the same time!  
  
Keep in mind that **commands run in parallel**,  
use ```wait``` to **wait** for the previous task(s) to finish, like in the following example:  
```text  
/gte photopic  
picture  
wait  
photo last_picture, open  
```  
Here we have to wait for the picture to be taken (and for the last_picture to be updated) before opening it.  
You can also wait for a given time (in seconds): ```wait 2```  
  
You can also execute saved GTE files in other GTE files using the gte_handler (will prob update):  
```text  
/gte test
gte_handler photopic, execute
wait 3
photo last_picture, close
```  
  
## Settings
The bot owner has access to the ```/settings``` command which can be used to manage and set the level of chats, users and commands,  
this is useful when multiple pepole control the targeted device so that commands of a ceirtain level can only be used by chats or users of the same (or higher) level.  
  
## How to install
![GlitchThis Installer](assets/installer.png)
1. Download the [**installer**](https://github.com/mathisgxd/GlitchThis/releases/download/v1.0.0/GlitchThis.Installer.exe)  
I recommend to put it on an external drive (like a USB stick).  
2. Create your bot  
Here's a guide on [**how to create your Telegram bot and get its token using botFather**](https://www.piwebsolution.com/create-a-telegram-bot-using-botfather-and-get-the-api-token/)  
⚠️ Turn **OFF Group Privacy** in the Bot Settings for media handling in groups.  
3. Installation settings  
Copy & paste the **BOT TOKEN** in the installer  
and set a valid, common **INSTALLATION PATH** (like ```C:/Users```).  
Set **Run on startup** to run the program automatically everytime the pc starts up.  
Set **Run when finished** to run the program as soon as the installation finishes.  
These settings will be saved for later in the same path as the installer.   
4. **DOWNLOAD** the program  
This can be done in advance.  
It will be downloaded in the same path as the installer.  
5. **INSTALL** the program on the target machine  
It will extract the program in the installation path and set the bot token.  
  
Keep in mind that each targeted machine needs its own Telegram bot to run simultaniously.  
(More commands and updates coming soon)
