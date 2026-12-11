from pathlib import Path
import sys

MAIN_PATH = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
INSTALLATION_SAVE_PATH =  MAIN_PATH / "settings.json"
LOGO_PATH = Path(__file__).resolve().parent / "logo.png"
ICO_PATH = Path(__file__).resolve().parent / "logo.ico"
ZIP_PATH = MAIN_PATH / "GlitchThis.zip"