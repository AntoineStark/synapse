"""HistoryStore — persist and retrieve chat message history as JSON."""

from __future__ import annotations

from pathlib import Path

from synapse.types import ChatMessage


class HistoryStore:
    """Manages chat history as JSON files on the filesystem.

    Directory layout under data_dir:
        chats/
        └── {chat_id}/
            └── history.json
    """

    def __init__(self, data_dir: Path) -> None:
        self._data_dir = data_dir

    def load(self, chat_id: str) -> list[ChatMessage]:
        """Load the full message history for a chat."""
        ...

    def append(self, chat_id: str, message: ChatMessage) -> None:
        """Append a message to a chat's history."""
        ...

    def save(self, chat_id: str, messages: list[ChatMessage]) -> None:
        """Overwrite a chat's history with the given messages."""
        ...

    def list_chats(self) -> list[str]:
        """Return all known chat IDs."""
        ...

    def delete(self, chat_id: str) -> None:
        """Delete a chat's history."""
        ...
