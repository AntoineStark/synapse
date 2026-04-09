"""Tests for SkillLoader."""

from __future__ import annotations


class TestSkillLoader:
    def test_load_directory(self, tmp_path) -> None:
        """Loading a directory returns Skill objects for each .md file."""
        ...

    def test_load_empty_directory(self, tmp_path) -> None:
        """Loading an empty directory returns an empty list."""
        ...

    def test_load_defaults(self) -> None:
        """load_defaults() returns the built-in skills."""
        ...

    def test_ignores_non_md_files(self, tmp_path) -> None:
        """Only .md files are loaded, other files are ignored."""
        ...

    def test_skill_name_from_filename(self, tmp_path) -> None:
        """Skill name is the filename without .md extension."""
        ...
