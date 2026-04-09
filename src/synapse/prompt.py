"""PromptBuilder — assembles the system prompt from skills, memory, and context."""

from __future__ import annotations

from synapse.skills.loader import Skill


class PromptBuilder:
    """Builds the system prompt injected at the start of every conversation.

    Combines:
    - Base instructions (how to use tools, behave, etc.)
    - Loaded skills (markdown sections)
    - Project-scoped memory summary
    - Chat-scoped memory summary
    - Current goals
    """

    def __init__(self, base_prompt: str | None = None) -> None:
        self._base_prompt = base_prompt

    def build(
        self,
        skills: list[Skill] | None = None,
        project_memories: str | None = None,
        chat_memories: str | None = None,
        goals: str | None = None,
    ) -> str:
        """Assemble the full system prompt string."""
        ...
