"""Built-in memory tools — read, write, list, delete project memories."""

from __future__ import annotations

from synapse.context import ToolContext
from synapse.memory.store import MemoryStore
from synapse.tools.decorator import tool


@tool(
    name="read_memory",
    description="Read a project memory file by name. Returns its full content.",
)
async def read_memory(
    name: str,
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """Read a memory file."""
    store = MemoryStore(_ctx.root_dir)
    text = store.read(name)
    if not text:
        return f"Memory '{name}' not found or empty."
    return text


@tool(
    name="write_memory",
    description=(
        "Write content to a project memory file. "
        "Content is added with a timestamp. "
        "Group related facts into broad categories "
        "(e.g., 'user-profile', 'project-notes') instead of one file per fact."
    ),
)
async def write_memory(
    name: str,
    content: str,
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """Write to a memory file."""
    store = MemoryStore(_ctx.root_dir)
    store.write(name, content)
    return f"Written to memory '{name}'."


@tool(
    name="list_memories",
    description="List all available project memory file names.",
)
async def list_memories(
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """List all memory files."""
    store = MemoryStore(_ctx.root_dir)
    files = store.list_files()
    if not files:
        return "No memories stored yet."
    return "\n".join(files)


@tool(
    name="delete_memory",
    description="Delete a project memory file by name.",
)
async def delete_memory(
    name: str,
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """Delete a memory file."""
    store = MemoryStore(_ctx.root_dir)
    if store.delete(name):
        return f"Deleted memory '{name}'."
    return f"Memory '{name}' not found."
