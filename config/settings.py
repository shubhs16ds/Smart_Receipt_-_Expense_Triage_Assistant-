import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

APP_TITLE = "Smart Receipt & Expense Triage Assistant"
GROQ_API_KEY = os.getenv("GROQ_API_KEY","").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b").strip()

#OPENAI_API_KEY = os.getenv("OPENAI_API_KEY","").strip()
#OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()

MAX_IMAGE_MB = int(os.getenv("MAX_IMAGE_MB", "8"))
SUPPORTED_IMAGE_TYPES = (".jpg", ".jpeg", ".png", ".webp")

STORAGE_DIR = PROJECT_ROOT / "storage"
LOG_DIR = PROJECT_ROOT / "logs"
EXPENSES_JSON_PATH = STORAGE_DIR / "expenses.json"
EXPENSES_CSV_PATH = STORAGE_DIR / "expenses.csv"
USAGE_JSON_PATH = STORAGE_DIR / "usage.json"
APP_LOG_PATH = LOG_DIR / "app.log"

STORAGE_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
