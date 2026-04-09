"""Context objects that flow through the agent system."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from synapse.types import TraceLevel


@dataclass
class ProjectConfig:
    """Immutable project-level configuration, set once at Agent creation."""

    project: str = ""
    store_dir: Path = field(default_factory=lambda: Path(".synapse"))
    model: str = "ollama_chat/qwen3:14b"
    skills_dir: Path | None = None
    max_iterations: int = 25
    max_retries: int = 2
    trace_level: TraceLevel = TraceLevel.CONVERSATION
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def root_dir(self) -> Path:
        """Effective storage root: store_dir/project or just store_dir."""
        if self.project:
            return self.store_dir / self.project
        return self.store_dir


@dataclass
class ChatContext:
    """Per-chat context, provided at each agent.chat() call."""

    chat_id: str = ""
    user: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolContext:
    """Runtime context injected into tool handlers that accept ``_ctx``."""

    chat_id: str
    root_dir: Path
    project: str
    user: str
    metadata: dict[str, Any] = field(default_factory=dict)


InputHandler = Callable[[str, list[dict[str, Any]]], Awaitable[str]]

ApprovalHandler = Callable[[str, dict[str, Any]], Awaitable[bool]]
