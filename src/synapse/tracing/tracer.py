"""Tracer — writes human-readable trace logs to .md files."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from synapse.types import ChatMessage, ToolCall, ToolResult, TraceLevel


class Tracer:
    """Writes trace logs for a single chat session.

    Output file: data_dir/chats/{chat_id}/trace.md

    Trace levels control what gets logged:
    - MINIMAL: start/end of chat, errors only.
    - CONVERSATION: system prompt, messages, tool calls/results, goals.
    - VERBOSE: everything — full payloads, timing details.
    """

    def __init__(self, data_dir: Path, chat_id: str, level: TraceLevel) -> None:
        self._path = data_dir / "chats" / chat_id / "trace.md"
        self._level = level
        self._depth = 0  # Indentation level for subagents

    def _write(self, text: str) -> None:
        """Append text to the trace file."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        indent = "│ " * self._depth
        lines = text.rstrip("\n").split("\n")
        indented = "\n".join(indent + line if line.strip() else "" for line in lines)
        with self._path.open("a", encoding="utf-8") as f:
            f.write(indented + "\n")

    def _timestamp(self) -> str:
        return datetime.now(timezone.utc).strftime("%H:%M:%S UTC")

    def log_start(self) -> None:
        """Log the start of a chat turn."""
        if self._level == TraceLevel.MINIMAL:
            self._write(f"\n---\n**Chat started** at {self._timestamp()}\n")
        else:
            self._write(f"\n---\n## Chat Turn — {self._timestamp()}\n")

    def log_system_prompt(self, prompt: str) -> None:
        """Log the system prompt (once per chat)."""
        if self._level == TraceLevel.MINIMAL:
            return
        self._write(f"\n### System Prompt\n\n```\n{prompt}\n```\n")

    def log_message(self, message: ChatMessage) -> None:
        """Log a chat message."""
        if self._level == TraceLevel.MINIMAL:
            return
        role = message.role.value.upper()
        content = message.content or "(no content)"
        self._write(f"\n**{role}:** {content}\n")

    def log_tool_call(self, call: ToolCall) -> None:
        """Log an outgoing tool call."""
        if self._level == TraceLevel.MINIMAL:
            return
        args_str = json.dumps(call.arguments, indent=2) if call.arguments else "{}"
        self._write(
            f"\n**TOOL CALL** → `{call.name}`\n"
            f"```json\n{args_str}\n```\n"
        )

    def log_tool_result(self, result: ToolResult) -> None:
        """Log a tool result."""
        if self._level == TraceLevel.MINIMAL:
            return
        status = "ERROR" if result.is_error else "OK"
        content = result.content
        if self._level != TraceLevel.VERBOSE and len(content) > 500:
            content = content[:500] + "...(truncated)"
        self._write(
            f"\n**TOOL RESULT** ← `{result.name}` [{status}]\n"
            f"```\n{content}\n```\n"
        )

    def log_error(self, error: str) -> None:
        """Log an error (always logged at all levels)."""
        self._write(f"\n**ERROR:** {error}\n")

    def log_end(self, iterations: int, usage_str: str = "") -> None:
        """Log the end of a chat turn."""
        parts = [f"**Turn complete** — {iterations} iteration(s)"]
        if usage_str:
            parts.append(f" — {usage_str}")
        self._write("\n" + "".join(parts) + "\n")

    def subagent_tracer(self, label: str) -> Tracer:
        """Create a child tracer for a subagent with increased indentation."""
        child = Tracer.__new__(Tracer)
        child._path = self._path  # same file
        child._level = self._level
        child._depth = self._depth + 1
        self._write(f"\n### Subagent: {label}\n")
        return child
