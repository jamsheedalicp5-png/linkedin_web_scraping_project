import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

LINKEDIN_EMAIL = os.environ.get("LINKEDIN_EMAIL")
LINKEDIN_PASSWORD = os.environ.get("LINKEDIN_PASSWORD")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL")

SEARCH_KEYWORD = os.environ.get("SEARCH_KEYWORD", "Python Developer")
SEARCH_LOCATION = os.environ.get("SEARCH_LOCATION", "India")
MAX_JOBS = int(os.environ.get("MAX_JOBS", "20"))