"""Serialization helpers for ChatMessage <-> dict (OpenAI format)."""

from __future__ import annotations

import json
from typing import Any

from synapse.types import ChatMessage, Role, ToolCall


def message_to_dict(msg: ChatMessage) -> dict[str, Any]:
    """Convert a ChatMessage to an OpenAI-format dict."""
    d: dict[str, Any] = {"role": msg.role.value}
    if msg.content is not None:
        d["content"] = msg.content
    if msg.tool_calls:
        d["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.name,
                    "arguments": json.dumps(tc.arguments),
                },
            }
            for tc in msg.tool_calls
        ]
    if msg.tool_call_id is not None:
        d["tool_call_id"] = msg.tool_call_id
    if msg.name is not None:
        d["name"] = msg.name
    return d


def message_from_dict(d: dict[str, Any]) -> ChatMessage:
    """Parse an OpenAI-format dict back to a ChatMessage."""
    tool_calls: list[ToolCall] = []
    for tc in d.get("tool_calls", []):
        if "function" in tc:
            args = tc["function"].get("arguments", "{}")
            if isinstance(args, str):
                args = json.loads(args)
            tool_calls.append(
                ToolCall(id=tc["id"], name=tc["function"]["name"], arguments=args)
            )
        else:
            args = tc.get("arguments", {})
            if isinstance(args, str):
                args = json.loads(args)
            tool_calls.append(ToolCall(id=tc["id"], name=tc["name"], arguments=args))

    return ChatMessage(
        role=Role(d["role"]),
        content=d.get("content"),
        tool_calls=tool_calls,
        tool_call_id=d.get("tool_call_id"),
        name=d.get("name"),
    )
