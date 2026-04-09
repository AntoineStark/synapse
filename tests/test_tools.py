"""Tests for the @tool decorator and ToolRegistry."""

from __future__ import annotations


class TestToolDecorator:
    def test_decorator_preserves_function(self) -> None:
        """@tool returns a callable that still works as a normal function."""
        ...

    def test_decorator_extracts_name_from_function(self) -> None:
        """Default tool name comes from the function name."""
        ...

    def test_decorator_uses_docstring_as_description(self) -> None:
        """Tool description defaults to the function's docstring."""
        ...

    def test_decorator_infers_parameters_from_hints(self) -> None:
        """Parameter schema is built from type hints and defaults."""
        ...

    def test_decorator_custom_name_overrides(self) -> None:
        """Explicit name= parameter overrides the function name."""
        ...

    def test_decorator_sets_requires_approval(self) -> None:
        """requires_approval=True is stored on the ToolDefinition."""
        ...


class TestToolRegistry:
    def test_register_and_get(self) -> None:
        """Register a tool, then retrieve it by name."""
        ...

    def test_get_unknown_returns_none(self) -> None:
        """Getting an unregistered tool returns None."""
        ...

    def test_to_openai_format(self) -> None:
        """to_openai_format() produces valid function-calling schema."""
        ...

    def test_names_lists_all(self) -> None:
        """names property returns all registered tool names."""
        ...

    def test_duplicate_name_raises(self) -> None:
        """Registering two tools with the same name raises an error."""
        ...


class TestToolExecutor:
    async def test_execute_calls_handler(self) -> None:
        """Executor invokes the tool's handler and returns a ToolResult."""
        ...

    async def test_execute_returns_error_on_failure(self) -> None:
        """Handler exception becomes ToolResult(is_error=True)."""
        ...

    async def test_execute_retries_on_failure(self) -> None:
        """Failed tool calls are retried up to max_retries."""
        ...

    async def test_approval_required_calls_handler(self) -> None:
        """Tools with requires_approval invoke the approval handler."""
        ...

    async def test_approval_denied_raises(self) -> None:
        """Denied approval raises ToolApprovalDenied."""
        ...
