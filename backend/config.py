from dotenv import load_dotenv
from pathlib import Path
import os
import sys

# PyInstaller ile paketlenmiş (kurulu) sürümde çalışıyorsak program klasörü salt
# okunurdur; ayar, veritabanı ve loglar ProgramData altında tutulur.
FROZEN = getattr(sys, "frozen", False)

if FROZEN:
    DATA_DIR = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "VirtualCabinet"
    DATA_DIR = Path(os.environ.get("VIRTUAL_CABINET_DATA", DATA_DIR))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FRONTEND_DIR = Path(sys._MEIPASS) / "frontend"
    _default_db = f"sqlite:///{(DATA_DIR / 'virtual_cabinet.db').as_posix()}"
    # override: makinede tanımlı alakasız bir PORT/HOST değişkeni ayarı ezmesin
    load_dotenv(DATA_DIR / ".env", override=True, encoding="utf-8-sig")
else:
    DATA_DIR = Path(__file__).parent
    FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
    _default_db = "sqlite:///./virtual_cabinet.db"
    load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", _default_db)
APP_TITLE = os.getenv("APP_TITLE", "Virtual Cabinet API")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
CHARGE_DEBOUNCE_SECONDS = int(os.getenv("CHARGE_DEBOUNCE_SECONDS", "5"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8420"))
