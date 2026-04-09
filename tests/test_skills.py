"""Tests for SkillLoader."""

from __future__ import annotations

from pathlib import Path

from synapse.skills.loader import SkillLoader


class TestSkillLoader:
    def test_load_directory(self, tmp_path: Path) -> None:
        (tmp_path / "greeting.md").write_text("# Hello\nBe friendly.")
        (tmp_path / "coding.md").write_text("# Code\nWrite clean code.")
        loader = SkillLoader()
        skills = loader.load_directory(tmp_path)
        assert len(skills) == 2
        names = [s.name for s in skills]
        assert "greeting" in names
        assert "coding" in names

    def test_load_empty_directory(self, tmp_path: Path) -> None:
        loader = SkillLoader()
        assert loader.load_directory(tmp_path) == []

    def test_load_defaults(self) -> None:
        loader = SkillLoader()
        skills = loader.load_defaults()
        assert len(skills) >= 1
        names = [s.name for s in skills]
        assert "base" in names

    def test_ignores_non_md_files(self, tmp_path: Path) -> None:
        (tmp_path / "skill.md").write_text("valid")
        (tmp_path / "notes.txt").write_text("ignored")
        (tmp_path / "data.json").write_text("{}")
        loader = SkillLoader()
        skills = loader.load_directory(tmp_path)
        assert len(skills) == 1

    def test_skill_name_from_filename(self, tmp_path: Path) -> None:
        (tmp_path / "my-skill.md").write_text("content")
        loader = SkillLoader()
        skills = loader.load_directory(tmp_path)
        assert skills[0].name == "my-skill"
