"""HistoryStore — persist and retrieve chat message history as JSON."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from synapse.messages import message_from_dict, message_to_dict
from synapse.types import ChatMessage


class HistoryStore:
    """Manages chat history as JSON files on the filesystem."""

    def __init__(self, root_dir: Path) -> None:
        self._root_dir = root_dir

    def _history_path(self, chat_id: str) -> Path:
        return self._root_dir / "chats" / chat_id / "history.json"

    def load(self, chat_id: str) -> list[ChatMessage]:
        """Load the full message history for a chat."""
        path = self._history_path(chat_id)
        if not path.exists():
            return []
        data = json.loads(path.read_text(encoding="utf-8"))
        return [message_from_dict(m) for m in data]

    def append(self, chat_id: str, message: ChatMessage) -> None:
        """Append a message to a chat's history."""
        messages = self.load(chat_id)
        messages.append(message)
        self.save(chat_id, messages)

    def save(self, chat_id: str, messages: list[ChatMessage]) -> None:
        """Overwrite a chat's history with the given messages."""
        path = self._history_path(chat_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = [message_to_dict(m) for m in messages]
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def list_chats(self) -> list[str]:
        """Return all known chat IDs."""
        chats_dir = self._root_dir / "chats"
        if not chats_dir.exists():
            return []
        return sorted(
            d.name
            for d in chats_dir.iterdir()
            if d.is_dir() and (d / "history.json").exists()
        )

    def delete(self, chat_id: str) -> None:
        """Delete a chat's entire directory."""
        chat_dir = self._root_dir / "chats" / chat_id
        if chat_dir.exists():
            shutil.rmtree(chat_dir)
