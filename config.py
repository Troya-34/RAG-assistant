"""
Configuration module for the Personal Assistant Telegram Bot.
Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN is not set in .env file")

# Coordinator chat for low-confidence RAG escalation
_coordinator_raw = os.getenv("COORDINATOR_TELEGRAM_ID", "").strip()
COORDINATOR_TELEGRAM_ID = int(_coordinator_raw) if _coordinator_raw else None

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in .env file")

# OpenAI API base URL
OPENAI_BASE_URL = "https://api.openai.com/v1"

# Bot Modes
class BotMode:
    TEXT = "text"
    RAG = "rag"

DEFAULT_MODE = BotMode.RAG

# OpenAI Models
GPT_MODEL = "gpt-4o"
GPT_MINI_MODEL = "gpt-4o-mini"
WHISPER_MODEL = "whisper-1"

# Data paths
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
CACHE_DIR = BASE_DIR / "cache"
MEMORY_DIR = BASE_DIR / "memory"
TOOLS_DIR = BASE_DIR / "tools"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
DOCUMENTS_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)
MEMORY_DIR.mkdir(exist_ok=True)
TOOLS_DIR.mkdir(exist_ok=True)

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = BASE_DIR / "bot.log"

# RAG Configuration
RAG_CHUNK_SIZE = 1000
RAG_CHUNK_OVERLAP = 200
RAG_TOP_K = 5
RAG_CONFIDENCE_THRESHOLD = float(os.getenv("RAG_CONFIDENCE_THRESHOLD", "0.85"))
RAG_FORCE_REINDEX_ON_START = os.getenv("RAG_FORCE_REINDEX_ON_START", "false").lower() == "true"

# OpenAI Settings
TEMPERATURE = 0.1
MAX_TOKENS = 1500
TELEGRAM_MESSAGE_LIMIT = int(os.getenv("TELEGRAM_MESSAGE_LIMIT", "4000"))

# Cache settings
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "86400"))
CACHE_MAX_ITEMS = int(os.getenv("CACHE_MAX_ITEMS", "1000"))
CACHE_FILE = CACHE_DIR / os.getenv("CACHE_FILE_NAME", "responses.json")

# Memory settings
MEMORY_MESSAGES_LIMIT = int(os.getenv("MEMORY_MESSAGES_LIMIT", "20"))

# Google Sheets addresses settings (service account)
GOOGLE_SERVICE_ACCOUNT_JSON_PATH = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON_PATH", "")
GOOGLE_SHEETS_SPREADSHEET_ID = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID", "")
GOOGLE_SHEETS_WORKSHEET_NAME = os.getenv("GOOGLE_SHEETS_WORKSHEET_NAME", "")
ADDRESS_HEADER_ROW = int(os.getenv("ADDRESS_HEADER_ROW", "1"))
ADDRESS_CITY_COLUMN = os.getenv("ADDRESS_CITY_COLUMN", "city")
ADDRESS_VALUE_COLUMN = os.getenv("ADDRESS_VALUE_COLUMN", "address")

