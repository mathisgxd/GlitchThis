import requests
import os
import zipfile
#import io
import subprocess
from win32com.client import Dispatch
#import shutil
import pythoncom
#import time

EXE_NAME = "GlitchThis.exe"

def download(zip_path: str = "GlitchThis.zip"):
    #zip_path = f"{download_path}/GlitchThis.zip"

    print("Getting latest release...")
    try:
        release = requests.get(
            f"https://api.github.com/repos/mathisgxd/GlitchThis/releases/latest"
        ).json()

        asset = next(a for a in release["assets"] if a["name"].endswith(".zip"))

        response = requests.get(asset["browser_download_url"])
        response.raise_for_status()
    except Exception as e:
        raise Exception(f"Failed to get latest release:\n{e}")

    if os.path.exists(zip_path):
        print("Deleting previous download...")
        os.remove(zip_path)

    print("Downloading zip...")
    try:
        with open(zip_path, "wb") as f:
            f.write(response.content)
    except Exception as e:
        raise Exception(f"Failed to download zip:\n{e}")

    print(f"Downloaded version: {release['tag_name']}")

def install(installation_path: str, token: str, run_when_finished: bool = True, run_on_startup: bool = True, zip_path: str = "GlitchThis.zip"):
    if not os.path.exists(zip_path):
        download(zip_path)
        
    folder_path = f"{installation_path}/GlitchThis"
    exe_path = f"{folder_path}/{EXE_NAME}"
    startup_path = os.path.join(os.environ["APPDATA"], "Microsoft\\Windows\\Start Menu\\Programs\\Startup")
    shortcut_path = os.path.join(startup_path, "GlitchThis.lnk")

    try:
        print("Closing the executable...")
        subprocess.run(f"taskkill /f /im \"{EXE_NAME}\"", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        #time.sleep(0.2)
    except:
        pass

    if not os.path.exists(folder_path):
        print("Making installation path...")
        os.mkdir(folder_path)

    #print("Installing...")
    print("Extracting zip...")
    try:
        with zipfile.ZipFile(zip_path) as archive:
            archive.extractall(installation_path)
    except Exception as e:
        raise Exception(f"Failed to extract zip:\n{e}")

    print("Setting token...")
    with open(f"{folder_path}/BotBase/.token", "w") as tokenfile:
        tokenfile.write(token)

    if os.path.exists(shortcut_path):
        print("Removing previous startup shortcut...")
        os.remove(shortcut_path)

    if run_on_startup:
        print("Creating startup shortcut...")
        pythoncom.CoInitialize()
        try:
            
            shell = Dispatch("WScript.Shell")
            shortcut = shell.CreateShortCut(shortcut_path)

            shortcut.Targetpath = exe_path
            shortcut.WorkingDirectory = os.path.dirname(exe_path)
            shortcut.save()
        finally:
            pythoncom.CoUninitialize()

    print("\nFINISHED!\n")

    if run_when_finished:
        print("Running...")
        try:
            subprocess.Popen([exe_path])
        except Exception as e:
            raise Exception(f"Failed to run on finish:\n{e}")

def download_and_install(installation_path: str, token: str, run_when_finished: bool = True, run_on_startup: bool = True, zip_path: str = "GlitchThis.zip"):
    download(zip_path)
    install(installation_path, token, run_when_finished, run_on_startup, zip_path)

