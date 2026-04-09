"""SkillLoader — loads .md skill files from a directory."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

_DEFAULT_SKILLS_DIR = Path(__file__).parent.parent / "default_skills"


@dataclass
class Skill:
    """A loaded skill: name + markdown content."""

    name: str
    content: str


class SkillLoader:
    """Loads .md skill files from directories."""

    def load_directory(self, path: Path) -> list[Skill]:
        """Load all .md files from a directory."""
        if not path.is_dir():
            return []
        return sorted(
            [
                Skill(name=f.stem, content=f.read_text(encoding="utf-8"))
                for f in path.iterdir()
                if f.suffix == ".md" and f.is_file()
            ],
            key=lambda s: s.name,
        )

    def load_defaults(self) -> list[Skill]:
        """Load the built-in default skills shipped with synapse."""
        return self.load_directory(_DEFAULT_SKILLS_DIR)
