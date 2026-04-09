"""Tests for built-in tools (memory, history)."""

from __future__ import annotations

from pathlib import Path

from synapse.context import ToolContext
from synapse.history.store import HistoryStore
from synapse.tools.builtin.history import list_chats_tool, load_chat_tool
from synapse.tools.builtin.memory import delete_memory, list_memories, read_memory, write_memory
from synapse.types import ChatMessage, Role


def _ctx(tmp_path: Path) -> ToolContext:
    return ToolContext(
        chat_id="test-chat",
        root_dir=tmp_path,
        project="",
        user="tester",
        metadata={},
    )


class TestWriteMemory:
    async def test_write_and_read(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await write_memory(name="notes", content="hello", _ctx=ctx)
        assert "Written" in result
        result = await read_memory(name="notes", _ctx=ctx)
        assert "hello" in result

    async def test_write_returns_written(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await write_memory(name="x", content="data", _ctx=ctx)
        assert "Written to memory 'x'" in result


class TestReadMemory:
    async def test_read_nonexistent(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await read_memory(name="nope", _ctx=ctx)
        assert "not found" in result


class TestListMemories:
    async def test_list_empty(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await list_memories(_ctx=ctx)
        assert "No memories" in result

    async def test_list_with_files(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await write_memory(name="a", content="x", _ctx=ctx)
        await write_memory(name="b", content="y", _ctx=ctx)
        result = await list_memories(_ctx=ctx)
        assert "a" in result
        assert "b" in result


class TestDeleteMemory:
    async def test_delete_existing(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await write_memory(name="temp", content="data", _ctx=ctx)
        result = await delete_memory(name="temp", _ctx=ctx)
        assert "Deleted" in result

    async def test_delete_nonexistent(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await delete_memory(name="nope", _ctx=ctx)
        assert "not found" in result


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
