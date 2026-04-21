"""Tests for SubagentRunner."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from synapse.context import ToolContext
from synapse.models.provider import ModelProvider
from synapse.subagent import SubagentRunner
from synapse.tools.decorator import tool
from synapse.tools.registry import ToolRegistry
from synapse.tracing.tracer import Tracer
from synapse.types import ChatMessage, Role, ToolCall, TraceLevel, Usage


def _make_ctx() -> ToolContext:
    return ToolContext(
        chat_id="sub-test", root_dir=Path("/tmp/test"),
        project="test", user="tester",
    )


def _mock_provider(final_content: str) -> ModelProvider:
    provider = ModelProvider.__new__(ModelProvider)
    provider.complete = AsyncMock(
        return_value=(
            ChatMessage(role=Role.ASSISTANT, content=final_content),
            Usage(),
        )
    )
    return provider


def _mock_provider_with_tool(
    tool_name: str, tool_args: dict, final_content: str,
) -> ModelProvider:
    provider = ModelProvider.__new__(ModelProvider)
    call_count = 0

    async def mock_complete(messages, tools=None):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return (
                ChatMessage(
                    role=Role.ASSISTANT, content=None,
                    tool_calls=[ToolCall(id="tc-1", name=tool_name, arguments=tool_args)],
                ),
                Usage(),
            )
        return (ChatMessage(role=Role.ASSISTANT, content=final_content), Usage())

    provider.complete = mock_complete
    return provider


class TestSubagentRunner:
    async def test_simple_response(self) -> None:
        provider = _mock_provider("subagent done")
        registry = ToolRegistry()
        runner = SubagentRunner(
            provider=provider, registry=registry,
            approval_handler=None, system_prompt="You are a helper.",
        )
        parent_msgs = [
            ChatMessage(role=Role.SYSTEM, content="system"),
            ChatMessage(role=Role.USER, content="parent question"),
        ]
        result = await runner.run("do something", parent_msgs, _make_ctx())
        assert result.content == "subagent done"

    async def test_inherits_parent_context(self) -> None:
        """Subagent messages include parent conversation (minus system prompt)."""
        captured_messages: list = []
        provider = ModelProvider.__new__(ModelProvider)

        async def mock_complete(messages, tools=None):
            captured_messages.extend(messages)
            return (
                ChatMessage(role=Role.ASSISTANT, content="done"),
                Usage(),
            )

        provider.complete = mock_complete
        registry = ToolRegistry()
        runner = SubagentRunner(
            provider=provider, registry=registry,
            system_prompt="You are a helper.",
        )
        parent_msgs = [
            ChatMessage(role=Role.SYSTEM, content="parent system"),
            ChatMessage(role=Role.USER, content="hello"),
            ChatMessage(role=Role.ASSISTANT, content="hi there"),
        ]
        await runner.run("subtask", parent_msgs, _make_ctx())

        # System prompt is the subagent's own, not parent's
        assert captured_messages[0].content == "You are a helper."
        # Parent user + assistant messages included
        assert captured_messages[1].content == "hello"
        assert captured_messages[2].content == "hi there"
        # Task prompt is last user message
        assert captured_messages[-1].content == "subtask"

    async def test_tool_names_filter(self) -> None:
        """Subagent can filter to a subset of tools."""
        @tool(description="Echo")
        async def echo(text: str) -> str:
            return text

        @tool(description="Secret")
        async def secret() -> str:
            return "classified"

        registry = ToolRegistry()
        registry.register(echo.__tool_definition__)
        registry.register(secret.__tool_definition__)

        provider = _mock_provider_with_tool("echo", {"text": "hi"}, "echoed: hi")
        runner = SubagentRunner(
            provider=provider, registry=registry,
            system_prompt="helper",
        )
        result = await runner.run(
            "echo hi", [], _make_ctx(), tool_names=["echo"],
        )
        assert result.content == "echoed: hi"

    async def test_subagent_with_tool_call(self) -> None:
        @tool(description="Add")
        async def add(a: int, b: int) -> str:
            return str(a + b)

        registry = ToolRegistry()
        registry.register(add.__tool_definition__)
        provider = _mock_provider_with_tool("add", {"a": 1, "b": 2}, "result is 3")
        runner = SubagentRunner(
            provider=provider, registry=registry,
            system_prompt="math helper",
        )
        result = await runner.run("add 1+2", [], _make_ctx())
        assert result.content == "result is 3"
        assert len(result.tool_calls_made) == 1

    async def test_subagent_trace_indented(self, tmp_path: Path) -> None:
        provider = _mock_provider("traced result")
        registry = ToolRegistry()
        runner = SubagentRunner(
            provider=provider, registry=registry,
            system_prompt="helper",
        )
        tracer = Tracer(tmp_path, "test-chat", TraceLevel.CONVERSATION)
        tracer.log_start()
        await runner.run(
            "subtask", [], _make_ctx(), tracer=tracer,
        )
        tracer.log_end(1, "")
        trace_file = tmp_path / "chats" / "test-chat" / "trace.md"
        assert trace_file.exists()
        content = trace_file.read_text()
        # Subagent section should be indented with │ prefix at depth 1
        assert "### Subagent: subtask" in content
        assert "│ **ASSISTANT:** traced result" in content

    async def test_max_iterations_respected(self) -> None:
        """Subagent max_iterations is enforced."""
        provider = ModelProvider.__new__(ModelProvider)
        provider.complete = AsyncMock(
            return_value=(
                ChatMessage(
                    role=Role.ASSISTANT,
                    tool_calls=[ToolCall(id="tc", name="noop", arguments={})],
                ),
                Usage(),
            )
        )

        @tool(description="Noop")
        async def noop() -> str:
            return "ok"

        registry = ToolRegistry()
        registry.register(noop.__tool_definition__)
        runner = SubagentRunner(
            provider=provider, registry=registry,
            system_prompt="helper", max_iterations=2,
        )
        from synapse.errors import MaxIterationsError
        with pytest.raises(MaxIterationsError):
            await runner.run("loop forever", [], _make_ctx())
