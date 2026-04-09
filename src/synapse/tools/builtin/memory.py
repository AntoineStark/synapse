"""Built-in memory tool — unified read/write/list/delete for project memories."""

from __future__ import annotations

from synapse.context import ToolContext
from synapse.memory.store import MemoryStore
from synapse.tools.decorator import tool


@tool(
    name="memory",
    description=(
        "Manage project memories. Memories persist across chats. "
        "Actions: 'read' (read a memory file), 'write' (append to a memory), "
        "'list' (list all memory files), 'delete' (remove a memory file). "
        "The 'main' memory is special — it's always visible to you."
    ),
)
async def memory_tool(
    action: str,
    name: str = "",
    content: str = "",
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """Manage project memories.

    Args:
        action: One of 'read', 'write', 'list', 'delete'.
        name: Memory file name (required for read/write/delete).
        content: Content to write (required for write).
    """
    store = MemoryStore(_ctx.root_dir)

    if action == "list":
        files = store.list_files()
        if not files:
            return "No memories stored yet."
        return "\n".join(files)

    if action == "read":
        if not name:
            return "Error: 'name' is required for read."
        text = store.read(name)
        if not text:
            return f"Memory '{name}' not found or empty."
        return text

    if action == "write":
        if not name:
            return "Error: 'name' is required for write."
        if not content:
            return "Error: 'content' is required for write."
        store.write(name, content)
        return f"Appended to memory '{name}'."

    if action == "delete":
        if not name:
            return "Error: 'name' is required for delete."
        if store.delete(name):
            return f"Deleted memory '{name}'."
        return f"Memory '{name}' not found."

    return f"Unknown action: '{action}'. Use 'read', 'write', 'list', or 'delete'."
