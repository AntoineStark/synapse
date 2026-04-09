"""Tests for PromptBuilder."""

from __future__ import annotations


class TestPromptBuilder:
    def test_build_with_defaults(self) -> None:
        """Building with no args produces the base prompt."""
        ...

    def test_build_includes_skills(self) -> None:
        """Skills are injected as sections in the system prompt."""
        ...

    def test_build_includes_memories(self) -> None:
        """Memory summaries appear in the system prompt."""
        ...

    def test_build_includes_goals(self) -> None:
        """Current goals are listed in the system prompt."""
        ...

    def test_custom_base_prompt(self) -> None:
        """User-provided base_prompt replaces the default."""
        ...
