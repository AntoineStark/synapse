"""Tests for message serialization."""

from __future__ import annotations

from synapse.messages import message_from_dict, message_to_dict
from synapse.types import ChatMessage, Role, ToolCall


class TestMessageSerialization:
    def test_simple_message_roundtrip(self) -> None:
        msg = ChatMessage(role=Role.USER, content="hello")
        d = message_to_dict(msg)
        restored = message_from_dict(d)
        assert restored.role == Role.USER
        assert restored.content == "hello"

    def test_tool_call_message_roundtrip(self) -> None:
        msg = ChatMessage(
            role=Role.ASSISTANT,
            content=None,
            tool_calls=[ToolCall(id="tc-1", name="search", arguments={"q": "test"})],
        )
        d = message_to_dict(msg)
        restored = message_from_dict(d)
        assert len(restored.tool_calls) == 1
        assert restored.tool_calls[0].name == "search"
        assert restored.tool_calls[0].arguments == {"q": "test"}

    def test_tool_result_message_roundtrip(self) -> None:
        msg = ChatMessage(
            role=Role.TOOL, content="42", tool_call_id="tc-1", name="calculate",
        )
        d = message_to_dict(msg)
        restored = message_from_dict(d)
        assert restored.role == Role.TOOL
        assert restored.tool_call_id == "tc-1"
        assert restored.name == "calculate"

    def test_to_dict_openai_format(self) -> None:
        msg = ChatMessage(
            role=Role.ASSISTANT,
            tool_calls=[ToolCall(id="tc-1", name="fn", arguments={"x": 1})],
        )
        d = message_to_dict(msg)
        assert d["tool_calls"][0]["type"] == "function"
        assert d["tool_calls"][0]["function"]["name"] == "fn"
        assert isinstance(d["tool_calls"][0]["function"]["arguments"], str)

    def test_to_dict_always_includes_content(self) -> None:
        """content key must always be present, even when None."""
        msg = ChatMessage(
            role=Role.ASSISTANT,
            content=None,
            tool_calls=[ToolCall(id="tc-1", name="fn", arguments={})],
        )
        d = message_to_dict(msg)
        assert "content" in d
        assert d["content"] is None

    def test_to_dict_content_none_no_tool_calls(self) -> None:
        """content=None without tool_calls still includes key."""
        msg = ChatMessage(role=Role.ASSISTANT, content=None)
        d = message_to_dict(msg)
        assert "content" in d
        assert d["content"] is None
