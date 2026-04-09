"""MemoryStore — read/write freeform text memory files."""

from __future__ import annotations

from pathlib import Path


class MemoryStore:
    """Manages freeform text memory files on the filesystem.

    Directory layout under data_dir:
        memories/
        ├── project/          # Project-scoped (shared across all chats)
        │   └── *.txt
        └── chats/
            └── {chat_id}/    # Chat-scoped
                └── *.txt
    """

    def __init__(self, data_dir: Path) -> None:
        self._data_dir = data_dir

    def read(self, scope: str, chat_id: str | None, path: str) -> str:
        """Read a memory file. Scope is 'project' or 'chat'."""
        ...

    def write(self, scope: str, chat_id: str | None, path: str, content: str) -> None:
        """Write content to a memory file."""
        ...

    def list_files(self, scope: str, chat_id: str | None) -> list[str]:
        """List all memory file paths in a scope."""
        ...
