"""Tests for the Agent class."""

from __future__ import annotations


class TestAgentInit:
    def test_creates_with_minimal_config(self) -> None:
        """Agent can be created with just project name."""
        ...

    def test_creates_data_dir_on_init(self) -> None:
        """Agent creates the data directory if it doesn't exist."""
        ...

    def test_registers_builtin_tools(self) -> None:
        """Agent registers memory, goals, and ask_user tools by default."""
        ...

    def test_registers_user_tools(self) -> None:
        """Agent registers user-provided tools."""
        ...


class TestAgentChat:
    async def test_chat_returns_chat_result(self) -> None:
        """agent.chat() returns a ChatResult with content."""
        ...

    async def test_chat_generates_ulid_when_no_chat_id(self) -> None:
        """agent.chat() auto-generates a ULID chat_id when omitted."""
        ...

    async def test_chat_persists_history(self) -> None:
        """Messages are saved to history after chat()."""
        ...

    async def test_chat_respects_max_iterations(self) -> None:
        """Agent loop stops after max_iterations."""
        ...


class TestAgentHelpers:
    async def test_list_chats_returns_ids(self) -> None:
        """list_chats() returns all known chat IDs."""
        ...

    async def test_get_history_returns_messages(self) -> None:
        """get_history() returns the full message list."""
        ...

    async def test_delete_chat_removes_data(self) -> None:
        """delete_chat() removes history, memory, and trace files."""
        ...
