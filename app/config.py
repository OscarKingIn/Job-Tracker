import os
from dotenv import load_dotenv

# Load environment variables from .env

load_dotenv()

# --- API / Model settings ---

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Pick a widely available model by default

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# --- App settings ---

DB_PATH = os.getenv("DB_PATH", "job_tracker.db")

def has_openai():
    return bool(OPENAI_API_KEY)
