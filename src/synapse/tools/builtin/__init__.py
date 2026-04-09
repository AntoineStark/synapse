"""Built-in tools shipped with synapse."""

from __future__ import annotations

from synapse.tools.builtin.history import list_chats_tool, load_chat_tool
from synapse.tools.builtin.memory import memory_tool

# Mapping of built-in tool group names to their tool functions
BUILTIN_TOOL_GROUPS: dict[str, list] = {
    "memory": [memory_tool],
    "history": [list_chats_tool, load_chat_tool],
}

ALL_BUILTIN_TOOLS = [t for group in BUILTIN_TOOL_GROUPS.values() for t in group]
