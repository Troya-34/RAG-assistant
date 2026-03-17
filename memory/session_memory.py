"""
Session memory module for dialogue continuity.
"""

from config import DEFAULT_MODE, MEMORY_MESSAGES_LIMIT


class SessionMemory:
    """Store per-user dialogue history and user settings."""

    def __init__(self):
        self._history = {}
        self._mode = {}
        self._pending_city_request = set()

    def get_history(self, user_id: int) -> list:
        return self._history.get(user_id, [])

    def add_message(self, user_id: int, role: str, content: str) -> None:
        if user_id not in self._history:
            self._history[user_id] = []
        self._history[user_id].append({"role": role, "content": content})
        if len(self._history[user_id]) > MEMORY_MESSAGES_LIMIT:
            self._history[user_id] = self._history[user_id][-MEMORY_MESSAGES_LIMIT:]

    def clear_history(self, user_id: int) -> None:
        self._history.pop(user_id, None)

    def get_mode(self, user_id: int) -> str:
        return self._mode.get(user_id, DEFAULT_MODE)

    def set_mode(self, user_id: int, mode: str) -> None:
        self._mode[user_id] = mode

    def set_pending_city_request(self, user_id: int) -> None:
        self._pending_city_request.add(user_id)

    def has_pending_city_request(self, user_id: int) -> bool:
        return user_id in self._pending_city_request

    def clear_pending_city_request(self, user_id: int) -> None:
        self._pending_city_request.discard(user_id)


user_sessions = SessionMemory()
