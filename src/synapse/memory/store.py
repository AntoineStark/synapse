"""MemoryStore — project-scoped freeform memory files."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


class MemoryStore:
    """Manages project-scoped memory files on the filesystem.

    Directory layout under root_dir:
        memories/
        ├── main.md           # Always injected into system prompt
        ├── api-notes.md
        └── ...
    """

    def __init__(self, root_dir: Path) -> None:
        self._dir = root_dir / "memories"

    def read(self, name: str) -> str:
        """Read a memory file by name (without extension)."""
        path = self._resolve(name)
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")

    def write(self, name: str, content: str) -> None:
        """Append content to a memory file with a timestamp separator.

        Creates the file if it doesn't exist.
        """
        self._dir.mkdir(parents=True, exist_ok=True)
        path = self._resolve(name)
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        entry = f"\n---\n_[{ts}]_\n{content}\n"
        if not path.exists():
            # First entry: no leading separator
            entry = f"_[{ts}]_\n{content}\n"
        with path.open("a", encoding="utf-8") as f:
            f.write(entry)

    def delete(self, name: str) -> bool:
        """Delete a memory file. Returns True if it existed."""
        path = self._resolve(name)
        if path.exists():
            path.unlink()
            return True
        return False

    def list_files(self) -> list[str]:
        """List all memory file names (without extension)."""
        if not self._dir.exists():
            return []
        return sorted(p.stem for p in self._dir.glob("*.md"))

    def read_main(self) -> str:
        """Read main.md — the memory always injected into the system prompt."""
        return self.read("main")

    def _resolve(self, name: str) -> Path:
        """Resolve a memory name to a file path, preventing path traversal."""
        safe_name = Path(name).name  # strip any directory components
        if not safe_name:
            raise ValueError(f"Invalid memory name: {name!r}")
        return self._dir / f"{safe_name}.md"
