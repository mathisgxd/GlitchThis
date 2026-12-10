from pathlib import Path
import sys

INSTALLATION_SAVE_PATH = Path(sys.executable or __file__).resolve().parent / "settings.json"
LOGO_PATH = Path(__file__).resolve().parent / "logo.png"
ZIP_PATH = Path(__file__).resolve().parent / "GlitchThis.zip"