"""Tests for HistoryStore."""

from __future__ import annotations


class TestHistoryStore:
    def test_save_and_load(self, tmp_data_dir) -> None:
        """Save messages then load them back identically."""
        ...

    def test_append_adds_message(self, tmp_data_dir) -> None:
        """Appending a message adds it to the existing history."""
        ...

    def test_load_empty_returns_empty_list(self, tmp_data_dir) -> None:
        """Loading a nonexistent chat returns an empty list."""
        ...

    def test_list_chats(self, tmp_data_dir) -> None:
        """list_chats() returns IDs of all chats with history files."""
        ...

    def test_delete_removes_history(self, tmp_data_dir) -> None:
        """delete() removes a chat's history file."""
        ...

    def test_roundtrip_preserves_tool_calls(self, tmp_data_dir) -> None:
        """Messages with tool_calls survive JSON serialization."""
        ...
