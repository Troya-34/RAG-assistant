"""
Configuration module for the Personal Assistant Telegram Bot.
Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Базовая директория
BASE_DIR = Path(__file__).parent

# Конфигурация Telegram-бота
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN is not set in .env file")

# Чат координатора для эскалации при низкой уверенности RAG
_coordinator_raw = os.getenv("COORDINATOR_TELEGRAM_ID", "").strip()
COORDINATOR_TELEGRAM_ID = int(_coordinator_raw) if _coordinator_raw else None

# Конфигурация OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in .env file")

# Базовый URL OpenAI API
OPENAI_BASE_URL = "https://api.openai.com/v1"

# Режимы бота
class BotMode:
    TEXT = "text"
    RAG = "rag"

DEFAULT_MODE = BotMode.RAG

# Модели OpenAI
GPT_MODEL = "gpt-4o"
GPT_MINI_MODEL = "gpt-4o-mini"
WHISPER_MODEL = "whisper-1"

# Пути к данным
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
CACHE_DIR = BASE_DIR / "cache"
MEMORY_DIR = BASE_DIR / "memory"
TOOLS_DIR = BASE_DIR / "tools"

# Создаём директории, если их нет
DATA_DIR.mkdir(exist_ok=True)
DOCUMENTS_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)
MEMORY_DIR.mkdir(exist_ok=True)
TOOLS_DIR.mkdir(exist_ok=True)

# Конфигурация логирования
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = BASE_DIR / "bot.log"

# Конфигурация RAG
RAG_CHUNK_SIZE = 1000
RAG_CHUNK_OVERLAP = 200
RAG_TOP_K = 5
RAG_CONFIDENCE_THRESHOLD = float(os.getenv("RAG_CONFIDENCE_THRESHOLD", "0.85"))
RAG_FORCE_REINDEX_ON_START = os.getenv("RAG_FORCE_REINDEX_ON_START", "false").lower() == "true"

# Настройки OpenAI
TEMPERATURE = 0.1
MAX_TOKENS = 1500
TELEGRAM_MESSAGE_LIMIT = int(os.getenv("TELEGRAM_MESSAGE_LIMIT", "4000"))

# Настройки кеша
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "86400"))
CACHE_MAX_ITEMS = int(os.getenv("CACHE_MAX_ITEMS", "1000"))
CACHE_FILE = CACHE_DIR / os.getenv("CACHE_FILE_NAME", "responses.json")

# Настройки памяти
MEMORY_MESSAGES_LIMIT = int(os.getenv("MEMORY_MESSAGES_LIMIT", "20"))

# Настройки адресов Google Sheets (service account)
GOOGLE_SERVICE_ACCOUNT_JSON_PATH = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON_PATH", "")
GOOGLE_SHEETS_SPREADSHEET_ID = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID", "")
GOOGLE_SHEETS_WORKSHEET_NAME = os.getenv("GOOGLE_SHEETS_WORKSHEET_NAME", "")
ADDRESS_HEADER_ROW = int(os.getenv("ADDRESS_HEADER_ROW", "1"))
ADDRESS_CITY_COLUMN = os.getenv("ADDRESS_CITY_COLUMN", "city")
ADDRESS_VALUE_COLUMN = os.getenv("ADDRESS_VALUE_COLUMN", "address")

