from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./virtual_cabinet.db")
APP_TITLE = os.getenv("APP_TITLE", "Virtual Cabinet API")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
CHARGE_DEBOUNCE_SECONDS = int(os.getenv("CHARGE_DEBOUNCE_SECONDS", "5"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
