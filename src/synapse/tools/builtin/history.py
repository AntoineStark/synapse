"""Built-in history tools — read-only access to past conversations."""

from __future__ import annotations

import json

from synapse.context import ToolContext
from synapse.history.store import HistoryStore
from synapse.messages import message_to_dict
from synapse.tools.decorator import tool


@tool(
    name="list_chats",
    description="List all past chat IDs for this project. Returns a newline-separated list.",
)
async def list_chats_tool(_ctx: ToolContext) -> str:
    """List all chat IDs."""
    store = HistoryStore(_ctx.root_dir)
    chats = store.list_chats()
    if not chats:
        return "No chats found."
    return "\n".join(chats)


@tool(
    name="load_chat",
    description="Load the full message history of a past chat by its ID.",
)
async def load_chat_tool(chat_id: str, _ctx: ToolContext) -> str:
    """Load a chat's message history."""
    store = HistoryStore(_ctx.root_dir)
    messages = store.load(chat_id)
    if not messages:
        return f"Chat '{chat_id}' not found or empty."
    return json.dumps([message_to_dict(m) for m in messages], indent=2)
