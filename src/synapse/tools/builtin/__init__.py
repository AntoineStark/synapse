"""Built-in tools shipped with synapse."""

from __future__ import annotations

from synapse.tools.builtin.goals import create_goals, list_goals, update_goal
from synapse.tools.builtin.history import list_chats_tool, load_chat_tool
from synapse.tools.builtin.memory import delete_memory, list_memories, read_memory, write_memory

# Mapping of built-in tool group names to their tool functions
BUILTIN_TOOL_GROUPS: dict[str, list] = {
    "memory": [read_memory, write_memory, list_memories, delete_memory],
    "history": [list_chats_tool, load_chat_tool],
    "goals": [create_goals, update_goal, list_goals],
}

ALL_BUILTIN_TOOLS = [t for group in BUILTIN_TOOL_GROUPS.values() for t in group]
