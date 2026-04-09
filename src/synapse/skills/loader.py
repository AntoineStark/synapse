"""SkillLoader — loads .md skill files from a directory."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Skill:
    """A loaded skill: name + markdown content."""

    name: str
    content: str


class SkillLoader:
    """Loads .md skill files from one or more directories.

    Each .md file becomes a Skill whose name is the filename (without extension)
    and whose content is the full file text.
    """

    def load_directory(self, path: Path) -> list[Skill]:
        """Load all .md files from a directory."""
        ...

    def load_defaults(self) -> list[Skill]:
        """Load the built-in default skills shipped with synapse."""
        ...
