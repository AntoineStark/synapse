"""Tracer — writes structured trace logs to .md files."""

from __future__ import annotations

from pathlib import Path

from synapse.types import ChatMessage, ToolCall, ToolResult, TraceLevel


class Tracer:
    """Writes trace logs for a single chat session.

    Output file: data_dir/chats/{chat_id}/trace.md

    Trace levels control what gets logged:
    - MINIMAL: start/end of chat call, errors only.
    - CONVERSATION: messages + tool calls.
    - VERBOSE: everything — token counts, timing, full payloads.

    Subagent traces are indented under their parent's section.
    """

    def __init__(self, data_dir: Path, chat_id: str, level: TraceLevel) -> None:
        self._data_dir = data_dir
        self._chat_id = chat_id
        self._level = level
        self._depth = 0  # Indentation level for subagents

    def log_message(self, message: ChatMessage) -> None:
        """Log a chat message."""
        ...

    def log_tool_call(self, call: ToolCall) -> None:
        """Log an outgoing tool call."""
        ...

    def log_tool_result(self, result: ToolResult) -> None:
        """Log a tool result."""
        ...

    def log_error(self, error: str) -> None:
        """Log an error."""
        ...

    def subagent_tracer(self, label: str) -> Tracer:
        """Create a child tracer for a subagent with increased indentation."""
        ...
