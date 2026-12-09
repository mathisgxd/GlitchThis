import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pyautogui
from src.BotBase import MediaHandler, data, Medium
import ctypes
import os
import subprocess
import qrcode
import io
import PIL
import pygame
import pygetwindow as gw
import pynput
import cv2
import random

import ChromeReader
import tempfile
import shutil
import uuid
#import os

import time

# Minimal locker base & mouse/keyboard lockers (used by GTLite)
class Locker:
    locked: bool = False

    @classmethod
    def lock(cls):
        if cls.locked:
            return False
        cls._lock()
        cls.locked = True
        return True

    @classmethod
    def unlock(cls):
        if not cls.locked:
            return False
        cls._unlock()
        cls.locked = False
        return True

    @classmethod
    def _lock(cls):
        pass

    @classmethod
    def _unlock(cls):
        pass

class MouseLocker(Locker):
    listener: pynput.mouse.Listener = None

    @classmethod
    def _lock(cls):
        cls.listener = pynput.mouse.Listener(suppress=True)
        cls.listener.start()

    @classmethod
    def _unlock(cls):
        if cls.listener:
            cls.listener.stop()
            cls.listener = None

class KeyboardLocker(Locker):
    listener: pynput.keyboard.Listener = None

    @classmethod
    def _lock(cls):
        cls.listener = pynput.keyboard.Listener(suppress=True)
        cls.listener.start()

    @classmethod
    def _unlock(cls):
        if cls.listener:
            cls.listener.stop()
            cls.listener = None

# Window helpers (used by GTLite)

def hotkey(*wargs):
    keyboard_locked = KeyboardLocker.locked

    if keyboard_locked:
        KeyboardLocker.unlock()
    pyautogui.hotkey(*wargs)
    if keyboard_locked:
        KeyboardLocker.lock()

def hide_windows():
    hotkey("win", "d")

def show_windows():
    hotkey("win", "d")

def close_window():
    hotkey("alt", "f4")

def close_tab():
    hotkey("ctrl", "w")

# Shutdown / restart / logoff / hibernate / crash (used by GTLite)
def shutdown():
    try:
        os.system("shutdown /s /f /t 0")
        return True
    except:
        return False

def restart():
    try:
        os.system("shutdown /r /f /t 0")
        return True
    except:
        return False

def logoff():
    try:
        os.system("shutdown /l")
        return True
    except:
        return False

def hibernate():
    try:
        os.system("shutdown /h")
        return True
    except:
        return False

def crash():
    try:
        ctypes.windll.ntdll.RtlAdjustPrivilege(19, True, False, ctypes.byref(ctypes.c_bool()))
        ctypes.windll.ntdll.NtRaiseHardError(0xC000007B, 0, None, None, 6, ctypes.byref(ctypes.c_uint()))
        return True
    except:
        return False

# Projector / display helpers (used by GTLite)
def disconnect_lim():
    try:
        subprocess.run(["DisplaySwitch.exe", "/internal"])
        return True
    except:
        return None

def connect_lim():
    try:
        subprocess.run(["DisplaySwitch.exe", "/clone"])
        return True
    except:
        return None

# Wifi profiler (used by GTLite)
class WifiProfiler:
    class Profile:
        def __init__(self, wifi_ssid: str):
            self.ssid = wifi_ssid
            self.get()
            self.get_password()
            self.security = 'WPA'
            self.qr_code: PIL.Image = None
            self.get_qr_code()

        def get(self):
            self.cmd_output = subprocess.check_output(f'netsh wlan show profile name="{self.ssid}" key=clear', shell=True, text=True)
            return self.cmd_output

        def get_password(self):
            try:
                self.password = subprocess.check_output(f'netsh wlan show profile name="{self.ssid}" key=clear | findstr "Contenuto chiave"', shell=True, text=True).splitlines()[0].split(":")[-1].strip()
            except:
                self.password = subprocess.check_output(f'netsh wlan show profile name="{self.ssid}" key=clear | findstr Key', shell=True, text=True).splitlines()[0].split(":")[-1].strip()
            return self.password

        def get_qr_code(self, as_bytes: bool = False):
            if not self.qr_code:
                qr_data = f"WIFI:T:{self.security};S:{self.ssid};P:{self.password};H:false;;"
                qr_code = qrcode.make(qr_data)
                self.qr_code = qr_code.get_image()

            if not as_bytes:
                return self.qr_code

            image_bytes = io.BytesIO()
            self.qr_code.save(image_bytes, format="PNG")
            image_bytes.seek(0)
            return image_bytes

        def __str__(self):
            return getattr(self, "cmd_output", "")

    profiles = []

    @classmethod
    def get_wifi_profiles(cls):
        cmd_output = subprocess.check_output("netsh wlan show profile", shell=True, text=True)
        cmd_output_lines = [line for line in cmd_output.splitlines() if ":" in line]
        wifi_ssids = [line.split(":")[-1].strip() for line in cmd_output_lines]
        wifi_ssids = [name for name in wifi_ssids if name != ""]
        cls.profiles = [cls.Profile(ssid) for ssid in wifi_ssids]
        return cls.profiles

    @classmethod
    def get_wifi_profile(cls, wifi_ssid: str):
        if (profile := [profile for profile in cls.profiles if profile.ssid == wifi_ssid]):
            return profile[0]
        profile = cls.Profile(wifi_ssid)
        if profile not in cls.profiles:
            cls.profiles.append(profile)
        return profile

# MEDIA CLASSES used by GTLite
pygame.mixer.init()

class AudioManager:
    sounds: dict[str, pygame.mixer.Sound] = {}

    @classmethod
    def get(cls, path):
        if path in cls.sounds:
            return cls.sounds[path]
        sound = pygame.mixer.Sound(path)
        cls.sounds[path] = sound
        return sound

    @classmethod
    def stop_all(cls):
        for sound in cls.sounds.values():
            sound.stop()

class Audio(MediaHandler.File):
    def __init__(self, medium: MediaHandler.Medium):
        super().__init__(medium)
        self.sound = AudioManager.get(self.path)

    def play(self):
        self.sound.play()

    def stop(self):
        self.sound.stop()

class Photo(MediaHandler.File):
    def set_as_background(self):
        absolute_path = os.path.abspath(self.path)
        ctypes.windll.user32.SystemParametersInfoW(20, 0, absolute_path, 0)

    """ def open(self):
        super().open() """

class Video(MediaHandler.File):
    def __init__(self, medium: MediaHandler.Medium):
        super().__init__(medium)

    def close(self):
        if windows := gw.getWindowsWithTitle("Lettore multimediale"):
            for window in windows:
                window.close()
        """ else:
            close_window() """
        
def reset_wallpaper():
    absolute_path = os.path.abspath("media/windows.png")
    ctypes.windll.user32.SystemParametersInfoW(20, 0, absolute_path, 0)

import re
import webbrowser

def is_url(text: str):
    return re.search(r'(https?://\S+)', text)

def open_site(url_or_query: str):
    if is_url(url_or_query):
        webbrowser.open_new(url_or_query)
    else:
        webbrowser.open_new(f"https://www.google.com/search?q={url_or_query}")

def open_notepad(text: str | None = None, delete_after: bool = False):
    path = "notepad.txt"
    with open(path, "w", encoding="utf-8") as txt_file:
        txt_file.write(text or "")

        subprocess.Popen(["notepad.exe", path])

        txt_file.close()

        # Delete file
        if delete_after:
            while True:
                try:
                    os.remove(path)
                    break
                except:
                    time.sleep(0.2)


def snap_photo(warmup_cycles: int = 0):
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if warmup_cycles:
        for _ in range(warmup_cycles):
            cap.grab()

    cap.grab()
    ret, frame = cap.retrieve()

    cap.release()

    #return frame if ret else None

    if not ret:
        return None
    
    medium_name = "last_snap.png"
    cv2.imwrite(f"media/photo/{medium_name}", frame)
    if not (medium := data.get(Medium, name=medium_name, type=Medium.Types.PHOTO)):
        medium = data.create_medium(Medium.Types.PHOTO, medium_name, custom_name="last_snap", chat=None, user=None)

    #print(medium)
    return frame
    


def execute_cmd(cmd: str) -> str:
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout

class WifiProfiler:
    class Profile:
        def __init__(self, wifi_ssid: str):
            self.ssid = wifi_ssid
            self.get()
            self.get_password()
            self.security = 'WPA'
            self.qr_code: PIL.Image = None
            self.get_qr_code()

        def get(self):
            self.cmd_output = subprocess.check_output(f'netsh wlan show profile name="{self.ssid}" key=clear', shell=True, text=True)
            return self.cmd_output

        def get_password(self):
            try:
                self.password = subprocess.check_output(f'netsh wlan show profile name="{self.ssid}" key=clear | findstr "Contenuto chiave"', shell=True, text=True).splitlines()[0].split(":")[-1].strip()
            except:
                self.password = subprocess.check_output(f'netsh wlan show profile name="{self.ssid}" key=clear | findstr Key', shell=True, text=True).splitlines()[0].split(":")[-1].strip()
            return self.password

        def get_qr_code(self, as_bytes: bool = False):
            if not self.qr_code:
                qr_data = f"WIFI:T:{self.security};S:{self.ssid};P:{self.password};H:false;;"
                qr_code = qrcode.make(qr_data)
                self.qr_code = qr_code.get_image()

            if not as_bytes:
                return self.qr_code

            image_bytes = io.BytesIO()
            self.qr_code.save(image_bytes, format="PNG")
            image_bytes.seek(0)
            return image_bytes

        def __str__(self):
            return getattr(self, "cmd_output", "")

    profiles = []

    @classmethod
    def get_wifi_profiles(cls):
        cmd_output = subprocess.check_output("netsh wlan show profile", shell=True, text=True)
        cmd_output_lines = [line for line in cmd_output.splitlines() if ":" in line]
        wifi_ssids = [line.split(":")[-1].strip() for line in cmd_output_lines]
        wifi_ssids = [name for name in wifi_ssids if name != ""]
        cls.profiles = [cls.Profile(ssid) for ssid in wifi_ssids]
        return cls.profiles

    @classmethod
    def get_wifi_profile(cls, wifi_ssid: str):
        if (profile := [profile for profile in cls.profiles if profile.ssid == wifi_ssid]):
            return profile[0]
        profile = cls.Profile(wifi_ssid)
        if profile not in cls.profiles:
            cls.profiles.append(profile)
        return profile

class GTEFiles:
    PATH: str = "GTEFiles"

    @classmethod
    def files(cls):
        return (filename.removesuffix(".gte") for filename in os.listdir(cls.PATH))


    @classmethod
    def load(cls, name: str):
        file_path = os.path.join(cls.PATH, name+ ".gte")
        
        with open(file_path, "r") as file:
            code = file.read()

        return code
    
    @classmethod
    def save(cls, name: str, code: str):
        file_path = os.path.join(cls.PATH, name + ".gte")
        
        with open(file_path, "w") as file:
            file.write(code)

    @classmethod
    def delete(cls, name: str):
        file_path = os.path.join(cls.PATH, name + ".gte")

        os.remove(file_path)

#import os

def close_chrome():
    os.system("taskkill /f /im chrome.exe")

""" # Light
import tinytuya
from enum import Enum

class LightColors(Enum):
    # Basic colors
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 0, 255)
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    YELLOW = (255, 255, 0)
    CYAN = (0, 255, 255)
    MAGENTA = (255, 0, 255)

    # Extended common colors
    ORANGE = (255, 165, 0)
    PINK = (255, 192, 203)
    PURPLE = (128, 0, 128)
    LIME = (50, 205, 50)
    TEAL = (0, 128, 128)
    INDIGO = (75, 0, 130)
    VIOLET = (238, 130, 238)
    BROWN = (165, 42, 42)
    GRAY = (128, 128, 128)
    SILVER = (192, 192, 192)
    GOLD = (255, 215, 0)

    # Light variants
    LIGHT_RED = (255, 102, 102)
    LIGHT_GREEN = (144, 238, 144)
    LIGHT_BLUE = (173, 216, 230)
    LIGHT_YELLOW = (255, 255, 224)
    LIGHT_PINK = (255, 182, 193)
    LIGHT_GRAY = (211, 211, 211)

    # Dark variants
    DARK_RED = (139, 0, 0)
    DARK_GREEN = (0, 100, 0)
    DARK_BLUE = (0, 0, 139)
    DARK_ORANGE = (255, 140, 0)
    DARK_PURPLE = (75, 0, 130)
    DARK_GRAY = (64, 64, 64)


light = tinytuya.BulbDevice(address="192.168.0.101", dev_id="bf25a50338bf17f950jnuy", local_key=":=*54ny`[XMUVSJ{", version=3.4)
#light.set_version("3.4")
light.turn_on()

def set_light_color(color: LightColors | tuple):
    color = color.value if type(color) == LightColors else color
    if color == (255, 255, 255):
        light.set_white(10, 300)
        return
    light.set_colour(*color)
set_light_color(LightColors.WHITE) """

if __name__ == "__main__":
    code = '''hide_windows
    show_windows
    wait 0.2
    photo ciao open'''

    #GTEFiles.save("test", code)

    #code = GTEFiles.load("test")
    #print(code)

    #GTEFiles.delete("test")

""" def GTE(code: str):
    lines = code.splitlines()

    for line in lines:
        words = line.split()
        command =  """