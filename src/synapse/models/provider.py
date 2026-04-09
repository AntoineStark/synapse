"""LiteLLM model provider — wraps litellm.acompletion."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

import litellm

from synapse.messages import message_to_dict
from synapse.types import ChatMessage, Role, ToolCall, ToolDefinition, Usage


@dataclass
class StreamDelta:
    """A single chunk from the model stream."""

    text: str = ""
    finished: bool = False
    message: ChatMessage | None = None
    usage: Usage = field(default_factory=Usage)


class ModelProvider:
    """Sends messages to an LLM via LiteLLM and parses the response."""

    def __init__(self, model: str, thinking: bool = False) -> None:
        self._model = model
        self._thinking = thinking

    async def complete(
        self,
        messages: list[ChatMessage],
        tools: list[ToolDefinition] | None = None,
    ) -> tuple[ChatMessage, Usage]:
        """Send a completion request and return (assistant_message, usage)."""
        kwargs = self._build_kwargs(messages, tools, stream=False)
        response = await litellm.acompletion(**kwargs)
        return _parse_response_message(response), _parse_usage(response)

    async def stream(
        self,
        messages: list[ChatMessage],
        tools: list[ToolDefinition] | None = None,
    ) -> AsyncIterator[StreamDelta]:
        """Stream a completion, yielding deltas. Last delta has finished=True."""
        kwargs = self._build_kwargs(messages, tools, stream=True)
        response = await litellm.acompletion(**kwargs)

        content_parts: list[str] = []
        tool_calls_data: dict[int, dict[str, str]] = {}

        async for chunk in response:
            choice = chunk.choices[0] if chunk.choices else None
            if not choice:
                continue
            delta = choice.delta

            if delta and delta.content:
                content_parts.append(delta.content)
                yield StreamDelta(text=delta.content)

            if delta and delta.tool_calls:
                for tc_delta in delta.tool_calls:
                    idx = getattr(tc_delta, "index", 0) or 0
                    if idx not in tool_calls_data:
                        tool_calls_data[idx] = {"id": "", "name": "", "arguments": ""}
                    if tc_delta.id:
                        tool_calls_data[idx]["id"] = tc_delta.id
                    if tc_delta.function and tc_delta.function.name:
                        tool_calls_data[idx]["name"] = tc_delta.function.name
                    if tc_delta.function and tc_delta.function.arguments:
                        tool_calls_data[idx]["arguments"] += tc_delta.function.arguments

        tool_calls = _assemble_tool_calls(tool_calls_data)
        content = "".join(content_parts) or None
        message = ChatMessage(role=Role.ASSISTANT, content=content, tool_calls=tool_calls)
        yield StreamDelta(finished=True, message=message, usage=Usage())

    def _build_kwargs(
        self,
        messages: list[ChatMessage],
        tools: list[ToolDefinition] | None,
        stream: bool,
    ) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "model": self._model,
            "messages": [message_to_dict(m) for m in messages],
            "stream": stream,
        }
        if tools:
            kwargs["tools"] = _format_tools(tools)
        if self._model.startswith(("ollama/", "ollama_chat/")):
            kwargs["extra_body"] = {"think": self._thinking}
        return kwargs


def _parse_response_message(response: Any) -> ChatMessage:
    """Extract a ChatMessage from a LiteLLM response."""
    msg = response.choices[0].message
    tool_calls: list[ToolCall] = []
    if msg.tool_calls:
        for tc in msg.tool_calls:
            args = tc.function.arguments
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {}
            tool_calls.append(ToolCall(id=tc.id, name=tc.function.name, arguments=args))
    return ChatMessage(role=Role.ASSISTANT, content=msg.content, tool_calls=tool_calls)


def _parse_usage(response: Any) -> Usage:
    """Extract token usage from a LiteLLM response."""
    u = getattr(response, "usage", None)
    if not u:
        return Usage()
    return Usage(
        prompt_tokens=getattr(u, "prompt_tokens", 0) or 0,
        completion_tokens=getattr(u, "completion_tokens", 0) or 0,
        total_tokens=getattr(u, "total_tokens", 0) or 0,
    )


def _format_tools(tools: list[ToolDefinition]) -> list[dict[str, Any]]:
    """Convert ToolDefinitions to OpenAI function-calling format."""
    return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters,
            },
        }
        for t in tools
    ]


def _assemble_tool_calls(data: dict[int, dict[str, str]]) -> list[ToolCall]:
    """Assemble accumulated streaming tool call deltas into ToolCall objects."""
    result = []
    for idx in sorted(data.keys()):
        tc = data[idx]
        try:
            arguments = json.loads(tc["arguments"]) if tc["arguments"] else {}
        except json.JSONDecodeError:
            arguments = {}
        result.append(ToolCall(id=tc["id"], name=tc["name"], arguments=arguments))
    return result
