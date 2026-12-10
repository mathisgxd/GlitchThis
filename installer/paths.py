from pathlib import Path
import sys

MAIN_PATH = Path(__file__ or sys.executable).resolve().parent
INSTALLATION_SAVE_PATH =  MAIN_PATH / "settings.json"
LOGO_PATH = Path(__file__).resolve().parent / "logo.png"
ZIP_PATH = MAIN_PATH / "GlitchThis.zip"