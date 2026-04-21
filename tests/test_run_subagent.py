"""Tests for run_subagent tool and ToolRegistry.filter."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock

from synapse.context import ToolContext
from synapse.tools.builtin.subagent import run_subagent
from synapse.tools.decorator import tool
from synapse.tools.registry import ToolRegistry
from synapse.types import ChatChunk, ChatResult, ChunkType


def _make_ctx(**overrides) -> ToolContext:
    defaults = {
        "chat_id": "test-chat",
        "root_dir": Path("/tmp/test"),
        "project": "test",
        "user": "tester",
        "metadata": {},
    }
    defaults.update(overrides)
    return ToolContext(**defaults)


class TestRunSubagentTool:
    async def test_calls_factory_from_metadata(self) -> None:
        mock_result = ChatResult(content="subagent answer", chat_id="test")
        mock_chunks = [
            ChatChunk(
                type=ChunkType.TOKEN, delta="subagent answer", agent_path=["sub-1"]
            ),
        ]
        factory = AsyncMock(return_value=(mock_result, mock_chunks))
        ctx = _make_ctx(metadata={"_subagent_factory": factory})

        handler = run_subagent.__tool_definition__.handler
        result = await handler(prompt="do something", tool_names=None, _ctx=ctx)

        factory.assert_awaited_once_with("do something", None)
        assert result == "subagent answer"
        assert ctx.metadata["_subagent_chunks"] == mock_chunks

    async def test_passes_tool_names(self) -> None:
        mock_result = ChatResult(content="done", chat_id="test")
        factory = AsyncMock(return_value=(mock_result, []))
        ctx = _make_ctx(metadata={"_subagent_factory": factory})

        handler = run_subagent.__tool_definition__.handler
        await handler(prompt="task", tool_names=["echo", "add"], _ctx=ctx)

        factory.assert_awaited_once_with("task", ["echo", "add"])

    async def test_no_factory_returns_error(self) -> None:
        ctx = _make_ctx()
        handler = run_subagent.__tool_definition__.handler
        result = await handler(prompt="task", tool_names=None, _ctx=ctx)
        assert "not available" in result.lower()

    async def test_tool_has_correct_schema(self) -> None:
        defn = run_subagent.__tool_definition__
        assert defn.name == "run_subagent"
        assert "prompt" in defn.parameters["properties"]
        assert "tool_names" in defn.parameters["properties"]


class TestRegistryFilter:
    def test_filter_returns_subset(self) -> None:
        @tool(description="A")
        async def alpha() -> str:
            return "a"

        @tool(description="B")
        async def beta() -> str:
            return "b"

        @tool(description="C")
        async def gamma() -> str:
            return "c"

        registry = ToolRegistry()
        registry.register(alpha.__tool_definition__)
        registry.register(beta.__tool_definition__)
        registry.register(gamma.__tool_definition__)

        filtered = registry.filter(["alpha", "gamma"])
        assert set(filtered.names) == {"alpha", "gamma"}
        assert filtered.get("beta") is None

    def test_filter_ignores_unknown_names(self) -> None:
        @tool(description="A")
        async def alpha() -> str:
            return "a"

        registry = ToolRegistry()
        registry.register(alpha.__tool_definition__)

        filtered = registry.filter(["alpha", "nonexistent"])
        assert filtered.names == ["alpha"]

    def test_filter_empty_list(self) -> None:
        @tool(description="A")
        async def alpha() -> str:
            return "a"

        registry = ToolRegistry()
        registry.register(alpha.__tool_definition__)

        filtered = registry.filter([])
        assert len(filtered) == 0
