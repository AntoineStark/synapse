"""Tests for the @tool decorator, ToolRegistry, and ToolExecutor."""

from __future__ import annotations

from pathlib import Path

import pytest

from synapse.context import ToolContext
from synapse.errors import ToolApprovalDenied
from synapse.tools.decorator import tool
from synapse.tools.executor import ToolExecutor
from synapse.tools.registry import ToolRegistry
from synapse.types import ToolCall

# --- Test fixtures (decorated functions) ---

@tool(description="Add two numbers")
async def add_numbers(a: int, b: int) -> str:
    """Add a and b."""
    return str(a + b)


@tool(name="greet", description="Greet someone")
async def greet_user(name: str, greeting: str = "Hello") -> str:
    return f"{greeting}, {name}!"


@tool(requires_approval=True, description="Dangerous operation")
async def dangerous_op(target: str) -> str:
    return f"Operated on {target}"


@tool(description="Tool with context")
async def ctx_tool(message: str, *, _ctx: ToolContext) -> str:
    return f"project={_ctx.project} chat={_ctx.chat_id}: {message}"


@tool()
async def failing_tool(x: str) -> str:
    raise ValueError("always fails")


def _make_ctx() -> ToolContext:
    return ToolContext(
        chat_id="test-chat", root_dir=Path("/tmp/test"),
        project="test", user="tester",
    )


# --- Test @tool decorator ---

class TestToolDecorator:
    def test_decorator_preserves_function(self) -> None:
        assert callable(add_numbers)

    def test_decorator_extracts_name_from_function(self) -> None:
        assert add_numbers.__tool_definition__.name == "add_numbers"

    def test_decorator_uses_explicit_description(self) -> None:
        assert add_numbers.__tool_definition__.description == "Add two numbers"

    def test_decorator_infers_parameters_from_hints(self) -> None:
        defn = add_numbers.__tool_definition__
        props = defn.parameters["properties"]
        assert props["a"]["type"] == "integer"
        assert props["b"]["type"] == "integer"
        assert defn.parameters["required"] == ["a", "b"]

    def test_decorator_custom_name_overrides(self) -> None:
        assert greet_user.__tool_definition__.name == "greet"

    def test_decorator_sets_requires_approval(self) -> None:
        assert dangerous_op.__tool_definition__.requires_approval is True
        assert add_numbers.__tool_definition__.requires_approval is False

    def test_decorator_optional_params_not_required(self) -> None:
        defn = greet_user.__tool_definition__
        assert "name" in defn.parameters["required"]
        assert "greeting" not in defn.parameters["required"]

    def test_decorator_skips_underscore_params(self) -> None:
        defn = ctx_tool.__tool_definition__
        assert "_ctx" not in defn.parameters["properties"]
        assert "message" in defn.parameters["properties"]

    def test_decorator_uses_docstring_as_description(self) -> None:
        @tool()
        async def my_tool(x: str) -> str:
            """This is from docstring."""
            return x
        assert my_tool.__tool_definition__.description == "This is from docstring."

    def test_decorator_fallback_name_when_no_docstring(self) -> None:
        @tool()
        async def unnamed_tool(x: str) -> str:
            return x
        assert "unnamed_tool" in unnamed_tool.__tool_definition__.description


# --- Test ToolRegistry ---

class TestToolRegistry:
    def test_register_and_get(self) -> None:
        reg = ToolRegistry()
        reg.register(add_numbers.__tool_definition__)
        assert reg.get("add_numbers") is not None

    def test_get_unknown_returns_none(self) -> None:
        reg = ToolRegistry()
        assert reg.get("nonexistent") is None

    def test_to_openai_format(self) -> None:
        reg = ToolRegistry()
        reg.register(add_numbers.__tool_definition__)
        fmt = reg.to_openai_format()
        assert len(fmt) == 1
        assert fmt[0]["type"] == "function"
        assert fmt[0]["function"]["name"] == "add_numbers"
        assert "parameters" in fmt[0]["function"]

    def test_names_lists_all(self) -> None:
        reg = ToolRegistry()
        reg.register(add_numbers.__tool_definition__)
        reg.register(greet_user.__tool_definition__)
        assert set(reg.names) == {"add_numbers", "greet"}

    def test_duplicate_name_raises(self) -> None:
        reg = ToolRegistry()
        reg.register(add_numbers.__tool_definition__)
        with pytest.raises(ValueError, match="already registered"):
            reg.register(add_numbers.__tool_definition__)


# --- Test ToolExecutor ---

class TestToolExecutor:
    async def test_execute_calls_handler(self) -> None:
        reg = ToolRegistry()
        reg.register(add_numbers.__tool_definition__)
        executor = ToolExecutor(reg)
        result = await executor.execute(
            ToolCall(id="1", name="add_numbers", arguments={"a": 2, "b": 3}),
            _make_ctx(),
        )
        assert result.content == "5"
        assert not result.is_error

    async def test_execute_returns_error_on_failure(self) -> None:
        reg = ToolRegistry()
        reg.register(failing_tool.__tool_definition__)
        executor = ToolExecutor(reg, max_retries=0)
        result = await executor.execute(
            ToolCall(id="1", name="failing_tool", arguments={"x": "test"}),
            _make_ctx(),
        )
        assert result.is_error
        assert "always fails" in result.content

    async def test_execute_retries_on_failure(self) -> None:
        call_count = 0

        @tool(description="Fails once then succeeds")
        async def flaky_tool(x: str) -> str:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise ValueError("transient error")
            return "success"

        reg = ToolRegistry()
        reg.register(flaky_tool.__tool_definition__)
        executor = ToolExecutor(reg, max_retries=1)
        result = await executor.execute(
            ToolCall(id="1", name="flaky_tool", arguments={"x": "test"}),
            _make_ctx(),
        )
        assert result.content == "success"
        assert call_count == 2

    async def test_execute_unknown_tool(self) -> None:
        executor = ToolExecutor(ToolRegistry())
        result = await executor.execute(
            ToolCall(id="1", name="unknown", arguments={}), _make_ctx(),
        )
        assert result.is_error
        assert "Unknown tool" in result.content

    async def test_approval_required_calls_handler(self) -> None:
        reg = ToolRegistry()
        reg.register(dangerous_op.__tool_definition__)

        async def approve(name: str, args: dict) -> bool:
            return True

        executor = ToolExecutor(reg, approval_handler=approve)
        result = await executor.execute(
            ToolCall(id="1", name="dangerous_op", arguments={"target": "test"}),
            _make_ctx(),
        )
        assert result.content == "Operated on test"

    async def test_approval_denied_raises(self) -> None:
        reg = ToolRegistry()
        reg.register(dangerous_op.__tool_definition__)

        async def deny(name: str, args: dict) -> bool:
            return False

        executor = ToolExecutor(reg, approval_handler=deny)
        with pytest.raises(ToolApprovalDenied):
            await executor.execute(
                ToolCall(id="1", name="dangerous_op", arguments={"target": "test"}),
                _make_ctx(),
            )

    async def test_ctx_injection(self) -> None:
        reg = ToolRegistry()
        reg.register(ctx_tool.__tool_definition__)
        executor = ToolExecutor(reg)
        ctx = _make_ctx()
        result = await executor.execute(
            ToolCall(id="1", name="ctx_tool", arguments={"message": "hi"}), ctx,
        )
        assert "project=test" in result.content
        assert "chat=test-chat" in result.content
