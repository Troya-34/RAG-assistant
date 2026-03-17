"""
Simple persistent response cache for repeated questions.
"""

import json
import time
from pathlib import Path
from typing import Optional

from config import CACHE_ENABLED, CACHE_FILE, CACHE_MAX_ITEMS, CACHE_TTL_SECONDS
from utils.logging import logger


class ResponseCache:
    def __init__(self, cache_file: Path):
        self.cache_file = cache_file
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        self._data = self._load()

    def _load(self) -> dict:
        if not self.cache_file.exists():
            return {}
        try:
            with open(self.cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except Exception as e:
            logger.warning(f"Could not load cache file: {e}")
            return {}

    def _save(self) -> None:
        try:
            with open(self.cache_file, "w", encoding="utf-8") as f:
                json.dump(self._data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"Could not save cache file: {e}")

    @staticmethod
    def _normalize_key(question: str, mode: str) -> str:
        normalized = " ".join((question or "").strip().lower().split())
        return f"{mode}:{normalized}"

    def get(self, question: str, mode: str) -> Optional[str]:
        if not CACHE_ENABLED:
            return None
        key = self._normalize_key(question, mode)
        item = self._data.get(key)
        if not item:
            return None
        if time.time() - item.get("ts", 0) > CACHE_TTL_SECONDS:
            self._data.pop(key, None)
            self._save()
            return None
        return item.get("answer")

    def set(self, question: str, answer: str, mode: str) -> None:
        if not CACHE_ENABLED:
            return
        key = self._normalize_key(question, mode)
        self._data[key] = {"answer": answer, "ts": time.time()}
        if len(self._data) > CACHE_MAX_ITEMS:
            oldest_key = min(self._data.items(), key=lambda x: x[1].get("ts", 0))[0]
            self._data.pop(oldest_key, None)
        self._save()


response_cache = ResponseCache(CACHE_FILE)
