"""Tests for PromptBuilder."""

from __future__ import annotations

from synapse.prompt import PromptBuilder
from synapse.skills.loader import Skill


class TestPromptBuilder:
    def test_build_with_base(self) -> None:
        builder = PromptBuilder(base_prompt="You are helpful.")
        result = builder.build()
        assert "You are helpful." in result

    def test_build_includes_skills(self) -> None:
        builder = PromptBuilder(base_prompt="Base")
        skills = [Skill(name="coding", content="Write clean code.")]
        result = builder.build(skills=skills)
        assert "<skills>" in result
        assert "Write clean code." in result
        assert 'name="coding"' in result

    def test_build_includes_main_memory(self) -> None:
        builder = PromptBuilder(base_prompt="Base")
        result = builder.build(main_memory="Project overview here")
        assert "<mainMemory>" in result
        assert "Project overview here" in result

    def test_build_includes_memory_files(self) -> None:
        builder = PromptBuilder(base_prompt="Base")
        result = builder.build(memory_files=["api-notes", "design"])
        assert "<memoryFiles>" in result
        assert "- api-notes" in result
        assert "- design" in result

    def test_build_includes_goals(self) -> None:
        builder = PromptBuilder(base_prompt="Base")
        result = builder.build(goals="1. [x] Setup\n2. [ ] Implement")
        assert "<goals>" in result
        assert "Setup" in result

    def test_custom_base_prompt(self) -> None:
        builder = PromptBuilder(base_prompt="Custom instructions here")
        result = builder.build()
        assert "Custom instructions here" in result

    def test_empty_build(self) -> None:
        builder = PromptBuilder()
        result = builder.build()
        assert result == ""
