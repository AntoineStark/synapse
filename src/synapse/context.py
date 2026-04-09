"""Context objects that flow through the agent system."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from synapse.types import TraceLevel


@dataclass
class ProjectConfig:
    """Immutable project-level configuration, set once at Agent creation.

    Attributes:
        project: A short project identifier (used for storage paths).
        data_dir: Root directory for all persisted data (history, memory, logs).
        model: LiteLLM model string, e.g. "ollama/qwen3:14b".
        skills_dir: Path to a directory of .md skill files (user-provided).
        max_iterations: Hard limit on agent-loop rounds per chat call.
        max_retries: How many times a failed tool call can be retried.
        trace_level: Verbosity of trace logs.
        extra: Arbitrary user-provided metadata available to tools via context.
    """

    project: str
    data_dir: Path
    model: str = "ollama/qwen3:14b"
    skills_dir: Path | None = None
    max_iterations: int = 25
    max_retries: int = 2
    trace_level: TraceLevel = TraceLevel.CONVERSATION
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class ChatContext:
    """Per-chat context, provided at each agent.chat() call.

    Attributes:
        chat_id: Unique conversation identifier (auto-generated if omitted).
        user: Optional user/caller identifier.
        metadata: Arbitrary per-call metadata available to tools.
    """

    chat_id: str = ""
    user: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


InputHandler = Callable[[str, list[dict[str, Any]]], Awaitable[str]]
"""Async callback the developer provides for the ask_user tool.

Signature: async def handler(prompt: str, options: list[dict]) -> str
"""

ApprovalHandler = Callable[[str, dict[str, Any]], Awaitable[bool]]
"""Async callback for tool-approval gates.

Signature: async def handler(tool_name: str, arguments: dict) -> bool
"""
