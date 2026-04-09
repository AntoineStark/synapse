"""PromptBuilder — assembles the system prompt from skills, memory, and context."""

from __future__ import annotations

from synapse.skills.loader import Skill


class PromptBuilder:
    """Builds the system prompt injected at the start of every conversation."""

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
        parts: list[str] = []

        if self._base_prompt:
            parts.append(self._base_prompt)

        if skills:
            parts.append(self._format_skills(skills))

        if project_memories:
            parts.append(f"<projectMemories>\n{project_memories}\n</projectMemories>")

        if chat_memories:
            parts.append(f"<chatMemories>\n{chat_memories}\n</chatMemories>")

        if goals:
            parts.append(f"<goals>\n{goals}\n</goals>")

        return "\n\n".join(parts)

    def _format_skills(self, skills: list[Skill]) -> str:
        """Format skills as XML-ish sections."""
        sections = [
            f'<skill name="{skill.name}">\n{skill.content}\n</skill>'
            for skill in skills
        ]
        return "<skills>\n" + "\n\n".join(sections) + "\n</skills>"
