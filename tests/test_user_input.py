"""Tests for ask_user tool and INPUT_REQUEST streaming flow."""

from __future__ import annotations

from pathlib import Path

import pytest

from synapse.context import ToolContext
from synapse.errors import InputRequired
from synapse.loop import AgentLoop
from synapse.models.provider import ModelProvider, StreamDelta
from synapse.tools.builtin.user_input import ask_user
from synapse.tools.executor import ToolExecutor
from synapse.tools.registry import ToolRegistry
from synapse.types import ChatMessage, ChunkType, Role, ToolCall, Usage


def _make_ctx() -> ToolContext:
    return ToolContext(
        chat_id="test-chat", root_dir=Path("/tmp/test"),
        project="test", user="tester",
    )


class TestAskUserTool:
    async def test_raises_input_required(self) -> None:
        with pytest.raises(InputRequired) as exc_info:
            await ask_user.__tool_definition__.handler(
                prompt="What color?", options=None,
            )
        assert exc_info.value.prompt == "What color?"

    async def test_raises_with_options(self) -> None:
        opts = [{"label": "Red"}, {"label": "Blue"}]
        with pytest.raises(InputRequired) as exc_info:
            await ask_user.__tool_definition__.handler(
                prompt="Pick one", options=opts,
            )
        assert exc_info.value.options == opts

    async def test_tool_has_correct_schema(self) -> None:
        defn = ask_user.__tool_definition__
        assert defn.name == "ask_user"
        assert "prompt" in defn.parameters["properties"]


def _mock_stream_provider_ask_then_respond(
    ask_args: dict, final_content: str,
) -> ModelProvider:
    """Mock stream provider: first call returns ask_user tool call, second returns text."""
    provider = ModelProvider.__new__(ModelProvider)
    call_count = 0

    async def mock_stream(messages, tools=None):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            msg = ChatMessage(
                role=Role.ASSISTANT, content=None,
                tool_calls=[ToolCall(id="tc-1", name="ask_user", arguments=ask_args)],
            )
            yield StreamDelta(finished=True, message=msg, usage=Usage())
        else:
            msg = ChatMessage(role=Role.ASSISTANT, content=final_content)
            yield StreamDelta(text=final_content)
            yield StreamDelta(finished=True, message=msg, usage=Usage())

    provider.stream = mock_stream
    return provider


class TestInputRequestInStream:
    """Test that the agent loop yields INPUT_REQUEST chunks."""

    async def test_stream_yields_input_request(self) -> None:
        """When ask_user is called in streaming, INPUT_REQUEST is yielded."""
        registry = ToolRegistry()
        registry.register(ask_user.__tool_definition__)
        executor = ToolExecutor(registry)
        provider = _mock_stream_provider_ask_then_respond(
            {"prompt": "What color?"}, "You chose red!",
        )

        loop = AgentLoop(provider, registry, executor)

        chunks = []
        async for chunk in loop.stream(
            [ChatMessage(role=Role.USER, content="ask me")], _make_ctx(),
        ):
            if chunk.type == ChunkType.INPUT_REQUEST and chunk.input_request:
                chunk.input_request.respond("red")
            chunks.append(chunk)

        types = [c.type for c in chunks]
        assert ChunkType.TOOL_CALL in types
        assert ChunkType.INPUT_REQUEST in types
        assert ChunkType.TOOL_RESULT in types
        assert ChunkType.DONE in types

        # The tool result should contain the user's response
        tool_result_chunks = [c for c in chunks if c.type == ChunkType.TOOL_RESULT]
        assert tool_result_chunks[0].tool_result.content == "red"

    async def test_stream_no_response_gives_default(self) -> None:
        """If respond() is not called, a default message is used."""
        registry = ToolRegistry()
        registry.register(ask_user.__tool_definition__)
        executor = ToolExecutor(registry)
        provider = _mock_stream_provider_ask_then_respond(
            {"prompt": "Question?"}, "ok",
        )

        loop = AgentLoop(provider, registry, executor)

        chunks = []
        async for chunk in loop.stream(
            [ChatMessage(role=Role.USER, content="ask me")], _make_ctx(),
        ):
            # Intentionally NOT calling respond()
            chunks.append(chunk)

        tool_result = [c for c in chunks if c.type == ChunkType.TOOL_RESULT][0]
        assert "No response" in tool_result.tool_result.content

    async def test_input_request_has_prompt_and_options(self) -> None:
        """INPUT_REQUEST chunk carries prompt and options from the tool call."""
        registry = ToolRegistry()
        registry.register(ask_user.__tool_definition__)
        executor = ToolExecutor(registry)
        opts = [{"label": "A"}, {"label": "B"}]
        provider = _mock_stream_provider_ask_then_respond(
            {"prompt": "Pick", "options": opts}, "done",
        )

        loop = AgentLoop(provider, registry, executor)

        chunks = []
        async for chunk in loop.stream(
            [ChatMessage(role=Role.USER, content="choose")], _make_ctx(),
        ):
            if chunk.type == ChunkType.INPUT_REQUEST and chunk.input_request:
                assert chunk.input_request.prompt == "Pick"
                assert chunk.input_request.options == opts
                chunk.input_request.respond("A")
            chunks.append(chunk)


class TestInputRequestInRun:
    """In non-streaming run(), InputRequired becomes an error ToolResult."""

    async def test_run_returns_error_for_ask_user(self) -> None:
        registry = ToolRegistry()
        registry.register(ask_user.__tool_definition__)
        executor = ToolExecutor(registry)

        provider = ModelProvider.__new__(ModelProvider)
        call_count = 0

        async def mock_complete(messages, tools=None):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return (
                    ChatMessage(
                        role=Role.ASSISTANT, content=None,
                        tool_calls=[ToolCall(
                            id="tc-1", name="ask_user",
                            arguments={"prompt": "Question?"},
                        )],
                    ),
                    Usage(),
                )
            return (ChatMessage(role=Role.ASSISTANT, content="ok no input"), Usage())

        provider.complete = mock_complete
        loop = AgentLoop(provider, registry, executor)
        result = await loop.run(
            [ChatMessage(role=Role.USER, content="ask")], _make_ctx(),
        )
        # The model got an error and produced a final text response
        assert result.content == "ok no input"
        # The tool result in messages should be an error
        tool_msgs = [m for m in result.messages if m.role == Role.TOOL]
        assert len(tool_msgs) == 1
        assert "not available" in tool_msgs[0].content.lower()
