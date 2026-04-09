"""Tests for MemoryStore."""

from __future__ import annotations


class TestMemoryStore:
    def test_write_and_read_project_memory(self, tmp_data_dir) -> None:
        """Write a project-scoped memory file, then read it back."""
        ...

    def test_write_and_read_chat_memory(self, tmp_data_dir) -> None:
        """Write a chat-scoped memory file, then read it back."""
        ...

    def test_read_nonexistent_returns_empty(self, tmp_data_dir) -> None:
        """Reading a file that doesn't exist returns empty string."""
        ...

    def test_list_project_memories(self, tmp_data_dir) -> None:
        """list_files('project') returns all project memory paths."""
        ...

    def test_list_chat_memories(self, tmp_data_dir) -> None:
        """list_files('chat', chat_id) returns that chat's memory paths."""
        ...

    def test_write_creates_directories(self, tmp_data_dir) -> None:
        """Writing to a nested path creates intermediate directories."""
        ...

    def test_overwrite_existing_memory(self, tmp_data_dir) -> None:
        """Writing to an existing file replaces its content."""
        ...
