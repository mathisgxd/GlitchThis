from typing import Any, Tuple
import re
import os
import json
from paths import *
from PIL import Image

import installer
import threading

import customtkinter as ctk

SAVE_PATH = INSTALLATION_SAVE_PATH

class GiantFont(ctk.CTkFont):
    def __init__(self):
        super().__init__(
            family="Segoe UI",
            size=30,
            weight="bold"
        )

class BigFont(ctk.CTkFont):
    def __init__(self):
        super().__init__(
            family="Segoe UI",
            size=16,
            weight="bold"
        )

class MidFont(ctk.CTkFont):
    def __init__(self):
        super().__init__(
            family="Segoe UI",
            size=16,
            weight="normal"
        )

class SubFont(ctk.CTkFont):
    def __init__(self):
        super().__init__(
            family="Segoe UI",
            size=13,
            weight="normal"
        )

class InputFrame(ctk.CTkFrame):
    def __init__(self, master: Any, text: str = "INPUT", placeholder_text: str = "Write here...", width: int = 200, height: int = 200, corner_radius: int | str | None = None, border_width: int | str | None = None, bg_color: str | Tuple[str, str] = "transparent", fg_color: str | Tuple[str, str] | None = "#1A1A1A", border_color: str | Tuple[str, str] | None = None, background_corner_colors: Tuple[str | Tuple[str, str]] | None = None, overwrite_preferred_drawing_method: str | None = None, **kwargs):
        super().__init__(master, width, height, corner_radius, border_width, bg_color, fg_color, border_color, background_corner_colors, overwrite_preferred_drawing_method, **kwargs)

        self.text_label = ctk.CTkLabel(self, text=text, width=210, compound="left", font=BigFont())
        self.entry = ctk.CTkEntry(self, placeholder_text=placeholder_text, width=350, font=MidFont(), corner_radius=10, border_width=3)

        self.entry.bind("<KeyRelease>", command=self.on_entry_update)

        self.text_label.pack(side=ctk.LEFT, padx=10, fill=ctk.BOTH, anchor=ctk.E)
        self.entry.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, anchor=ctk.W)

    def on_entry_update(self, _ = None):
        ...

class TokenFrame(InputFrame):
    def __init__(self, master: Any, text: str = "BOT TOKEN:", placeholder_text: str = "123456789:AAExampleFakeToken123456789_abcdefghijkl", width: int = 200, height: int = 200, corner_radius: int | str | None = None, border_width: int | str | None = None, bg_color: str | Tuple[str, str] = "transparent", fg_color: str | Tuple[str, str] | None = "#1A1A1A", border_color: str | Tuple[str, str] | None = None, background_corner_colors: Tuple[str | Tuple[str, str]] | None = None, overwrite_preferred_drawing_method: str | None = None, **kwargs):
        super().__init__(master, text, placeholder_text, width, height, corner_radius, border_width, bg_color, fg_color, border_color, background_corner_colors, overwrite_preferred_drawing_method, **kwargs)

    def on_entry_update(self, _ = None):
        token = self.entry.get()

        if len(token) == 0:
            self.entry.configure(border_color="gray")
        elif re.fullmatch(r"\d+:[A-Za-z0-9_-]+", token) is not None:
            self.entry.configure(border_color="green")
        else:
            self.entry.configure(border_color="red")

class PathFrame(InputFrame):
    def __init__(self, master: Any, text: str = "INSTALLATION PATH:", placeholder_text: str = "C://Users", width: int = 200, height: int = 200, corner_radius: int | str | None = None, border_width: int | str | None = None, bg_color: str | Tuple[str, str] = "transparent", fg_color: str | Tuple[str, str] | None = "#1A1A1A", border_color: str | Tuple[str, str] | None = None, background_corner_colors: Tuple[str | Tuple[str, str]] | None = None, overwrite_preferred_drawing_method: str | None = None, **kwargs):
        super().__init__(master, text, placeholder_text, width, height, corner_radius, border_width, bg_color, fg_color, border_color, background_corner_colors, overwrite_preferred_drawing_method, **kwargs)
        self.browse_button = ctk.CTkButton(self, text=". . .", width=50, command=self.on_browse)
        self.browse_button.pack(side=ctk.LEFT, padx=5)

    def on_entry_update(self, _ = None):
        installation_path = self.entry.get()

        if len(installation_path) == 0:
            self.entry.configure(border_color="gray")
        elif os.path.exists(installation_path):
            self.entry.configure(border_color="green")
        else:
            self.entry.configure(border_color="red")

    def on_browse(self, _ = None):
        self.entry.set(ctk.filedialog.askdirectory(initialdir="C://"))
        self.on_entry_update()
        self.master.on_entry_update()

class App(ctk.CTk):
    def __init__(self, autosave: bool = True, fg_color: str | Tuple[str, str] | None = "#080808", **kwargs):
        super().__init__(fg_color, **kwargs)

        self.title(f"GlitchThis Installer")
        self.iconbitmap(ICO_PATH)
        #self.geometry("1920x1080")

        self.autosave = autosave

        logo_image = ctk.CTkImage(Image.open(LOGO_PATH), size=(400, 400))
        logo_label = ctk.CTkLabel(self, image=logo_image, text="")

        logo_label.pack(padx=20, pady=20)

        self.token_frame = TokenFrame(self, height=250)
        self.path_frame = PathFrame(self, height=250)

        self.token_frame.entry.bind("<KeyRelease>", self.on_entry_update, add=True)
        self.path_frame.entry.bind("<KeyRelease>", self.on_entry_update, add=True)
        #self.path_frame.browse_button.bind("<KeyRelease>", self.on_entry_update, add=True)

        self.token_frame.pack(padx=10, expand=True, fill=ctk.X, pady=5)
        self.path_frame.pack(padx=10, expand=True, fill=ctk.X, pady=5)

        self.ticks_frame = ctk.CTkFrame(self, fg_color="#1A1A1A")

        self.startup_tick = ctk.CTkCheckBox(self.ticks_frame, text="Run on startup", font=BigFont(), fg_color="#1A1A1A", command=self.on_tick_update)
        self.run_tick = ctk.CTkCheckBox(self.ticks_frame, text="Run when finished", font=BigFont(), fg_color="#1A1A1A", command=self.on_tick_update)

        self.startup_tick.pack(pady=5, anchor=ctk.W)
        self.run_tick.pack(pady=5, anchor=ctk.W)

        self.ticks_frame.pack(anchor=ctk.W, padx=10, fill=ctk.X, expand=True, pady=5)

        buttons_frame = ctk.CTkFrame(self, height=250, fg_color="#1A1A1A")

        self.download_button = ctk.CTkButton(buttons_frame, text="✓ DOWNLOADED" if os.path.exists(ZIP_PATH) else "DOWNLOAD", height=32, command=self.on_download, fg_color="dark green", hover_color="green", font=BigFont())
        self.save_button = ctk.CTkButton(buttons_frame, text="SAVE", height=32, command=self.on_save, font=BigFont())
        self.install_button = ctk.CTkButton(buttons_frame, text="INSTALL", height=32, command=self.on_install, fg_color="dark red", hover_color="red", font=BigFont())

        #self.save_button.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=5)
        self.download_button.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=5)
        self.install_button.pack(side=ctk.RIGHT, fill=ctk.BOTH, expand=True, padx=5)

        buttons_frame.pack(fill=ctk.X, expand=True, padx=10, pady=5)

        self.load()

    def on_save(self):
        data = {"token": self.token_frame.entry.get(),
                "installation_path": self.path_frame.entry.get(),
                "run_when_finished": self.run_tick.get(),
                "run_on_startup": self.startup_tick.get()}

        with open(SAVE_PATH, "w") as savefile:
            json.dump(data, savefile)

    def load(self):
        if not os.path.exists(SAVE_PATH):
            return

        with open(SAVE_PATH, "r") as savefile:
            data = json.load(savefile)

        if "token" in data.keys() and (token := data["token"]):
            self.token_frame.entry.set(token)
            self.token_frame.on_entry_update()
        if "installation_path" in data.keys() and (installation_path := data["installation_path"]):
            self.path_frame.entry.set(installation_path)
            self.path_frame.on_entry_update()
        if "run_when_finished" in data.keys():
            self.run_tick.set(bool(data["run_when_finished"]))
        if "run_on_startup" in data.keys():
            self.startup_tick.set(bool(data["run_on_startup"]))


    def on_entry_update(self, _ = None):
        token = self.token_frame.entry.get()
        installation_path = self.path_frame.entry.get()

        if (re.fullmatch(r"\d+:[A-Za-z0-9_-]+", token) is not None) and os.path.exists(installation_path):# and os.path.exists(ZIP_PATH):
            self.install_button.configure(state="normal")
        else:
            self.install_button.configure(state="disabled")

        if self.autosave:
            self.on_save()

    def on_tick_update(self, _ = None):
        if self.autosave:
            self.on_save()

    def _download(self, *args, **kwargs):
        installer.download(*args, **kwargs)
        self.after(0, self.on_download_finished)

    def _install(self, *args, **kwargs):
        installer.install(*args, **kwargs)
        self.after(0, self.on_install_finished)

    def on_download(self):
        self.download_button.configure(state="disabled", text="DOWNLOADING...")
        self.install_button.configure(state="disabled")

        thread = threading.Thread(target=self._download, args=(ZIP_PATH,))
        thread.start()
        

    def on_install(self):
        self.install_button.configure(state="disabled", text="INSTALLING...")
        self.download_button.configure(state="disabled")

        token = self.token_frame.entry.get()
        installation_path = self.path_frame.entry.get()
        run_when_finished = bool(self.run_tick.get())
        run_on_startup = bool(self.startup_tick.get())
        
        thread = threading.Thread(target=self._install, args=(installation_path, token, run_when_finished, run_on_startup, ZIP_PATH))
        thread.start()

    def on_download_finished(self):
        self.download_button.configure(state="normal", text="✓ DOWNLOADED")
        self.on_entry_update()

    def on_install_finished(self):
        self.download_button.configure(state="normal", text="✓ DOWNLOADED")
        self.install_button.configure(state="normal", text="✓ INSTALLED")

if __name__ == "__main__":
    app = App()
    app.mainloop()