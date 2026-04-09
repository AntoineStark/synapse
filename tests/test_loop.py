"""Tests for AgentLoop."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from synapse.context import ToolContext
from synapse.errors import MaxIterationsError
from synapse.loop import AgentLoop
from synapse.models.provider import ModelProvider
from synapse.tools.decorator import tool
from synapse.tools.executor import ToolExecutor
from synapse.tools.registry import ToolRegistry
from synapse.types import ChatMessage, Role, ToolCall, Usage


def _make_ctx() -> ToolContext:
    return ToolContext(
        chat_id="test-chat", root_dir=Path("/tmp/test"),
        project="test", user="tester",
    )


def _mock_provider_simple(content: str) -> ModelProvider:
    """Mock provider that returns a simple text response."""
    provider = ModelProvider.__new__(ModelProvider)
    provider.complete = AsyncMock(
        return_value=(
            ChatMessage(role=Role.ASSISTANT, content=content),
            Usage(prompt_tokens=10, completion_tokens=5, total_tokens=15),
        )
    )
    return provider


def _mock_provider_with_tool_call(
    tool_name: str, tool_args: dict, final_content: str,
) -> ModelProvider:
    """Mock provider that calls a tool then responds."""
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


class TestAgentLoop:
    async def test_simple_response_no_tools(self) -> None:
        provider = _mock_provider_simple("Hello!")
        registry = ToolRegistry()
        executor = ToolExecutor(registry)
        loop = AgentLoop(provider, registry, executor)
        messages = [ChatMessage(role=Role.USER, content="hi")]
        result = await loop.run(messages, _make_ctx())
        assert result.content == "Hello!"
        assert result.iterations == 1
        assert result.usage.total_tokens == 15

    async def test_tool_call_and_response(self) -> None:
        @tool(description="Add numbers")
        async def add(a: int, b: int) -> str:
            return str(a + b)

        registry = ToolRegistry()
        registry.register(add.__tool_definition__)
        executor = ToolExecutor(registry)
        provider = _mock_provider_with_tool_call("add", {"a": 2, "b": 3}, "The sum is 5.")
        loop = AgentLoop(provider, registry, executor)
        messages = [ChatMessage(role=Role.USER, content="add 2+3")]
        result = await loop.run(messages, _make_ctx())
        assert result.content == "The sum is 5."
        assert len(result.tool_calls_made) == 1
        assert result.iterations == 2

    async def test_max_iterations_stops_loop(self) -> None:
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

        @tool(description="Does nothing")
        async def noop() -> str:
            return "ok"

        registry = ToolRegistry()
        registry.register(noop.__tool_definition__)
        executor = ToolExecutor(registry)
        loop = AgentLoop(provider, registry, executor, max_iterations=3)

        with pytest.raises(MaxIterationsError):
            await loop.run(
                [ChatMessage(role=Role.USER, content="loop")], _make_ctx(),
            )

    async def test_multiple_tool_calls_in_one_turn(self) -> None:
        @tool(description="Echo")
        async def echo(text: str) -> str:
            return text

        registry = ToolRegistry()
        registry.register(echo.__tool_definition__)
        executor = ToolExecutor(registry)
        provider = ModelProvider.__new__(ModelProvider)
        call_count = 0

        async def mock_complete(messages, tools=None):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return (
                    ChatMessage(
                        role=Role.ASSISTANT,
                        tool_calls=[
                            ToolCall(id="tc-1", name="echo", arguments={"text": "a"}),
                            ToolCall(id="tc-2", name="echo", arguments={"text": "b"}),
                        ],
                    ),
                    Usage(),
                )
            return (ChatMessage(role=Role.ASSISTANT, content="Done"), Usage())

        provider.complete = mock_complete
        loop = AgentLoop(provider, registry, executor)
        result = await loop.run(
            [ChatMessage(role=Role.USER, content="echo a and b")], _make_ctx(),
        )
        assert result.content == "Done"
        assert len(result.tool_calls_made) == 2

    async def test_duplicate_tool_call_skipped(self) -> None:
        """Model calling the same tool with same args across iterations is skipped."""
        handler_calls = 0

        @tool(description="Write memory")
        async def write_mem(name: str, content: str) -> str:
            nonlocal handler_calls
            handler_calls += 1
            return "Written."

        registry = ToolRegistry()
        registry.register(write_mem.__tool_definition__)
        executor = ToolExecutor(registry)
        provider = ModelProvider.__new__(ModelProvider)
        call_count = 0

        async def mock_complete(messages, tools=None):
            nonlocal call_count
            call_count += 1
            if call_count <= 3:
                # Model keeps calling the same tool 3 times
                return (
                    ChatMessage(
                        role=Role.ASSISTANT,
                        tool_calls=[ToolCall(
                            id=f"tc-{call_count}",
                            name="write_mem",
                            arguments={"name": "notes", "content": "hello"},
                        )],
                    ),
                    Usage(),
                )
            return (ChatMessage(role=Role.ASSISTANT, content="Done"), Usage())

        provider.complete = mock_complete
        loop = AgentLoop(provider, registry, executor)
        result = await loop.run(
            [ChatMessage(role=Role.USER, content="save")], _make_ctx(),
        )
        assert result.content == "Done"
        # Handler only called once, duplicates skipped
        assert handler_calls == 1

    async def test_duplicate_in_same_response_skipped(self) -> None:
        """Two identical tool calls in a single model response — second is skipped."""
        handler_calls = 0

        @tool(description="Echo")
        async def echo(text: str) -> str:
            nonlocal handler_calls
            handler_calls += 1
            return text

        registry = ToolRegistry()
        registry.register(echo.__tool_definition__)
        executor = ToolExecutor(registry)
        provider = ModelProvider.__new__(ModelProvider)
        call_count = 0

        async def mock_complete(messages, tools=None):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return (
                    ChatMessage(
                        role=Role.ASSISTANT,
                        tool_calls=[
                            ToolCall(id="tc-1", name="echo", arguments={"text": "a"}),
                            ToolCall(id="tc-2", name="echo", arguments={"text": "a"}),
                        ],
                    ),
                    Usage(),
                )
            return (ChatMessage(role=Role.ASSISTANT, content="Done"), Usage())

        provider.complete = mock_complete
        loop = AgentLoop(provider, registry, executor)
        result = await loop.run(
            [ChatMessage(role=Role.USER, content="echo a twice")], _make_ctx(),
        )
        assert handler_calls == 1
        # Both tool calls are recorded (model made them), but only first executed
        assert len(result.tool_calls_made) == 2

    async def test_different_args_not_skipped(self) -> None:
        """Same tool with different args should both execute."""
        handler_calls = 0

        @tool(description="Echo")
        async def echo(text: str) -> str:
            nonlocal handler_calls
            handler_calls += 1
            return text

        registry = ToolRegistry()
        registry.register(echo.__tool_definition__)
        executor = ToolExecutor(registry)
        provider = ModelProvider.__new__(ModelProvider)
        call_count = 0

        async def mock_complete(messages, tools=None):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return (
                    ChatMessage(
                        role=Role.ASSISTANT,
                        tool_calls=[
                            ToolCall(id="tc-1", name="echo", arguments={"text": "a"}),
                            ToolCall(id="tc-2", name="echo", arguments={"text": "b"}),
                        ],
                    ),
                    Usage(),
                )
            return (ChatMessage(role=Role.ASSISTANT, content="Done"), Usage())

        provider.complete = mock_complete
        loop = AgentLoop(provider, registry, executor)
        await loop.run(
            [ChatMessage(role=Role.USER, content="echo a and b")], _make_ctx(),
        )
        assert handler_calls == 2
