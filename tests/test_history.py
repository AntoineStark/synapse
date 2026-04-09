"""Tests for HistoryStore."""

from __future__ import annotations

from pathlib import Path

from synapse.history.store import HistoryStore
from synapse.types import ChatMessage, Role, ToolCall


class TestHistoryStore:
    def test_save_and_load(self, tmp_data_dir: Path) -> None:
        store = HistoryStore(tmp_data_dir)
        messages = [
            ChatMessage(role=Role.USER, content="hello"),
            ChatMessage(role=Role.ASSISTANT, content="hi there"),
        ]
        store.save("chat-1", messages)
        loaded = store.load("chat-1")
        assert len(loaded) == 2
        assert loaded[0].role == Role.USER
        assert loaded[0].content == "hello"
        assert loaded[1].content == "hi there"

    def test_append_adds_message(self, tmp_data_dir: Path) -> None:
        store = HistoryStore(tmp_data_dir)
        store.save("chat-1", [ChatMessage(role=Role.USER, content="first")])
        store.append("chat-1", ChatMessage(role=Role.ASSISTANT, content="second"))
        loaded = store.load("chat-1")
        assert len(loaded) == 2

    def test_load_empty_returns_empty_list(self, tmp_data_dir: Path) -> None:
        store = HistoryStore(tmp_data_dir)
        assert store.load("nonexistent") == []

    def test_list_chats(self, tmp_data_dir: Path) -> None:
        store = HistoryStore(tmp_data_dir)
        store.save("chat-a", [ChatMessage(role=Role.USER, content="a")])
        store.save("chat-b", [ChatMessage(role=Role.USER, content="b")])
        assert set(store.list_chats()) == {"chat-a", "chat-b"}

    def test_delete_removes_history(self, tmp_data_dir: Path) -> None:
        store = HistoryStore(tmp_data_dir)
        store.save("chat-1", [ChatMessage(role=Role.USER, content="data")])
        store.delete("chat-1")
        assert store.load("chat-1") == []
        assert "chat-1" not in store.list_chats()

    def test_roundtrip_preserves_tool_calls(self, tmp_data_dir: Path) -> None:
        store = HistoryStore(tmp_data_dir)
        messages = [
            ChatMessage(
                role=Role.ASSISTANT, content=None,
                tool_calls=[ToolCall(id="tc-1", name="search", arguments={"q": "test"})],
            ),
            ChatMessage(role=Role.TOOL, content="result", tool_call_id="tc-1", name="search"),
        ]
        store.save("chat-tc", messages)
        loaded = store.load("chat-tc")
        assert loaded[0].tool_calls[0].name == "search"
        assert loaded[0].tool_calls[0].arguments == {"q": "test"}
        assert loaded[1].tool_call_id == "tc-1"
