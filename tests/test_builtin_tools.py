"""Tests for built-in tools (memory, history)."""

from __future__ import annotations

from pathlib import Path

from synapse.context import ToolContext
from synapse.history.store import HistoryStore
from synapse.tools.builtin.history import list_chats_tool, load_chat_tool
from synapse.tools.builtin.memory import memory_tool
from synapse.types import ChatMessage, Role


def _ctx(tmp_path: Path) -> ToolContext:
    return ToolContext(
        chat_id="test-chat",
        root_dir=tmp_path,
        project="",
        user="tester",
        metadata={},
    )


class TestMemoryTool:
    async def test_write_and_read(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await memory_tool(action="write", name="notes", content="hello", _ctx=ctx)
        assert "Appended" in result
        result = await memory_tool(action="read", name="notes", _ctx=ctx)
        assert "hello" in result

    async def test_list(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await memory_tool(action="list", _ctx=ctx)
        assert "No memories" in result
        await memory_tool(action="write", name="a", content="x", _ctx=ctx)
        await memory_tool(action="write", name="b", content="y", _ctx=ctx)
        result = await memory_tool(action="list", _ctx=ctx)
        assert "a" in result
        assert "b" in result

    async def test_delete(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await memory_tool(action="write", name="temp", content="data", _ctx=ctx)
        result = await memory_tool(action="delete", name="temp", _ctx=ctx)
        assert "Deleted" in result
        result = await memory_tool(action="delete", name="temp", _ctx=ctx)
        assert "not found" in result

    async def test_read_nonexistent(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await memory_tool(action="read", name="nope", _ctx=ctx)
        assert "not found" in result

    async def test_write_missing_name(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await memory_tool(action="write", content="data", _ctx=ctx)
        assert "Error" in result

    async def test_write_missing_content(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await memory_tool(action="write", name="x", _ctx=ctx)
        assert "Error" in result

    async def test_unknown_action(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await memory_tool(action="foobar", _ctx=ctx)
        assert "Unknown action" in result


class TestHistoryTools:
    async def test_list_chats_empty(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await list_chats_tool(_ctx=ctx)
        assert "No chats" in result

    async def test_list_chats_with_data(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        store = HistoryStore(tmp_path)
        store.save("chat-1", [ChatMessage(role=Role.USER, content="hi")])
        store.save("chat-2", [ChatMessage(role=Role.USER, content="bye")])
        result = await list_chats_tool(_ctx=ctx)
        assert "chat-1" in result
        assert "chat-2" in result

    async def test_load_chat(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        store = HistoryStore(tmp_path)
        store.save("my-chat", [
            ChatMessage(role=Role.USER, content="hello"),
            ChatMessage(role=Role.ASSISTANT, content="world"),
        ])
        result = await load_chat_tool(chat_id="my-chat", _ctx=ctx)
        assert "hello" in result
        assert "world" in result

    async def test_load_nonexistent_chat(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await load_chat_tool(chat_id="nope", _ctx=ctx)
        assert "not found" in result
