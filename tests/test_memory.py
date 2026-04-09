"""Tests for MemoryStore."""

from __future__ import annotations

from synapse.memory.store import MemoryStore


class TestMemoryStore:
    def test_write_and_read(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        store.write("notes", "first entry")
        content = store.read("notes")
        assert "first entry" in content

    def test_read_nonexistent_returns_empty(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        assert store.read("nope") == ""

    def test_write_appends_with_timestamp(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        store.write("log", "entry one")
        store.write("log", "entry two")
        content = store.read("log")
        assert "entry one" in content
        assert "entry two" in content
        assert "---" in content  # separator between entries

    def test_list_files(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        store.write("alpha", "a")
        store.write("beta", "b")
        files = store.list_files()
        assert files == ["alpha", "beta"]

    def test_list_empty(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        assert store.list_files() == []

    def test_delete(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        store.write("temp", "data")
        assert store.delete("temp") is True
        assert store.read("temp") == ""
        assert store.delete("temp") is False

    def test_delete_nonexistent(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        assert store.delete("nope") is False

    def test_read_main(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        store.write("main", "project overview")
        assert "project overview" in store.read_main()

    def test_path_traversal_blocked(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        store.write("../escape", "evil")
        # Should be stored safely as "escape.md" inside memories/
        assert "escape" in store.list_files()
        assert not (tmp_data_dir / "escape.md").exists()

    def test_write_creates_directories(self, tmp_data_dir) -> None:
        store = MemoryStore(tmp_data_dir)
        store.write("first", "data")
        assert (tmp_data_dir / "memories" / "first.md").exists()
