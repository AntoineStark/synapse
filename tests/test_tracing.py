"""Tests for Tracer."""

from __future__ import annotations

from pathlib import Path

from synapse.tracing.tracer import Tracer
from synapse.types import ChatMessage, Role, ToolCall, ToolResult, TraceLevel


def _trace_path(tmp_path: Path, chat_id: str = "t1") -> Path:
    return tmp_path / "chats" / chat_id / "trace.md"


def _read_trace(tmp_path: Path, chat_id: str = "t1") -> str:
    return _trace_path(tmp_path, chat_id).read_text(encoding="utf-8")


class TestTracerConversation:
    """Tests at the default CONVERSATION level."""

    def test_log_start_creates_file(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tracer.log_start()
        assert _trace_path(tmp_path).exists()
        content = _read_trace(tmp_path)
        assert "Chat Turn" in content

    def test_log_system_prompt(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tracer.log_system_prompt("You are a helpful agent.")
        content = _read_trace(tmp_path)
        assert "System Prompt" in content
        assert "You are a helpful agent." in content

    def test_log_message_user(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tracer.log_message(ChatMessage(role=Role.USER, content="hello"))
        content = _read_trace(tmp_path)
        assert "USER" in content
        assert "hello" in content

    def test_log_message_assistant(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tracer.log_message(ChatMessage(role=Role.ASSISTANT, content="hi back"))
        content = _read_trace(tmp_path)
        assert "ASSISTANT" in content
        assert "hi back" in content

    def test_log_tool_call(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tc = ToolCall(id="tc-1", name="search", arguments={"q": "test"})
        tracer.log_tool_call(tc)
        content = _read_trace(tmp_path)
        assert "TOOL CALL" in content
        assert "search" in content
        assert '"q"' in content

    def test_log_tool_result(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        result = ToolResult(call_id="tc-1", name="search", content="found it")
        tracer.log_tool_result(result)
        content = _read_trace(tmp_path)
        assert "TOOL RESULT" in content
        assert "OK" in content
        assert "found it" in content

    def test_log_tool_result_error(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        result = ToolResult(
            call_id="tc-1", name="bad", content="failed", is_error=True,
        )
        tracer.log_tool_result(result)
        content = _read_trace(tmp_path)
        assert "ERROR" in content

    def test_log_error(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tracer.log_error("something broke")
        content = _read_trace(tmp_path)
        assert "ERROR" in content
        assert "something broke" in content

    def test_log_end(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tracer.log_end(3, "100 in / 50 out")
        content = _read_trace(tmp_path)
        assert "3 iteration(s)" in content
        assert "100 in / 50 out" in content

    def test_full_conversation_trace(self, tmp_path: Path) -> None:
        """End-to-end: a full conversation with tool calls produces readable trace."""
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        tracer.log_start()
        tracer.log_system_prompt("Be helpful.")
        tracer.log_message(ChatMessage(role=Role.USER, content="search for cats"))
        tracer.log_message(ChatMessage(role=Role.ASSISTANT, content=None))
        tracer.log_tool_call(
            ToolCall(id="tc-1", name="search", arguments={"q": "cats"}),
        )
        tracer.log_tool_result(
            ToolResult(call_id="tc-1", name="search", content="cats are great"),
        )
        tracer.log_message(
            ChatMessage(role=Role.ASSISTANT, content="I found info about cats."),
        )
        tracer.log_end(2, "200 in / 100 out")
        content = _read_trace(tmp_path)
        assert "Chat Turn" in content
        assert "cats are great" in content
        assert "2 iteration(s)" in content


class TestTracerMinimal:
    """Tests at MINIMAL level — only start/end/errors."""

    def test_minimal_skips_messages(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.MINIMAL)
        tracer.log_start()
        tracer.log_message(ChatMessage(role=Role.USER, content="hello"))
        tracer.log_tool_call(
            ToolCall(id="tc-1", name="test", arguments={}),
        )
        content = _read_trace(tmp_path)
        assert "hello" not in content
        assert "TOOL CALL" not in content

    def test_minimal_logs_errors(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.MINIMAL)
        tracer.log_error("boom")
        content = _read_trace(tmp_path)
        assert "boom" in content

    def test_minimal_skips_system_prompt(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.MINIMAL)
        tracer.log_system_prompt("secret prompt")
        assert not _trace_path(tmp_path).exists()


class TestTracerVerbose:
    """Tests at VERBOSE level — no truncation."""

    def test_verbose_no_truncation(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.VERBOSE)
        long_content = "x" * 1000
        result = ToolResult(call_id="tc-1", name="big", content=long_content)
        tracer.log_tool_result(result)
        content = _read_trace(tmp_path)
        assert "truncated" not in content
        assert long_content in content

    def test_conversation_truncates_long_results(self, tmp_path: Path) -> None:
        tracer = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        long_content = "x" * 1000
        result = ToolResult(call_id="tc-1", name="big", content=long_content)
        tracer.log_tool_result(result)
        content = _read_trace(tmp_path)
        assert "truncated" in content


class TestTracerSubagent:
    def test_subagent_tracer_increases_depth(self, tmp_path: Path) -> None:
        parent = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        child = parent.subagent_tracer("researcher")
        parent.log_message(ChatMessage(role=Role.USER, content="parent msg"))
        child.log_message(ChatMessage(role=Role.USER, content="child msg"))
        content = _read_trace(tmp_path)
        assert "Subagent: researcher" in content
        # Child messages should be indented with │ prefix
        for line in content.split("\n"):
            if "child msg" in line:
                assert line.startswith("│ ")
                break

    def test_subagent_writes_to_same_file(self, tmp_path: Path) -> None:
        parent = Tracer(tmp_path, "t1", TraceLevel.CONVERSATION)
        child = parent.subagent_tracer("helper")
        child.log_message(ChatMessage(role=Role.USER, content="child"))
        # Both write to the same trace file
        content = _read_trace(tmp_path)
        assert "child" in content
