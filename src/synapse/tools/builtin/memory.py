"""Built-in memory tools — read, write, list memories."""

from __future__ import annotations


async def memory_read(scope: str, path: str) -> str:
    """Read a memory file. Scope is 'project' or 'chat'."""
    ...


async def memory_write(scope: str, path: str, content: str) -> str:
    """Write content to a memory file. Creates the file if it doesn't exist."""
    ...


async def memory_list(scope: str) -> str:
    """List all memory files in the given scope."""
    ...
