"""ToolExecutor — runs tool calls with approval gates and error handling."""

from __future__ import annotations

import inspect
from typing import Any

from synapse.context import ApprovalHandler, ToolContext
from synapse.errors import InputRequired, ToolApprovalDenied
from synapse.tools.registry import ToolRegistry
from synapse.types import ToolCall, ToolResult


class ToolExecutor:
    """Executes tool calls requested by the model."""

    def __init__(
        self,
        registry: ToolRegistry,
        approval_handler: ApprovalHandler | None = None,
        max_retries: int = 2,
    ) -> None:
        self._registry = registry
        self._approval_handler = approval_handler
        self._max_retries = max_retries

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        """Execute a single tool call and return the result."""
        definition = self._registry.get(call.name)
        if not definition:
            return ToolResult(
                call_id=call.id, name=call.name,
                content=f"Unknown tool: {call.name}", is_error=True,
            )
        if definition.requires_approval:
            await self._check_approval(call)
        if not definition.handler:
            return ToolResult(
                call_id=call.id, name=call.name,
                content=f"Tool '{call.name}' has no handler", is_error=True,
            )
        return await self._run_with_retries(call, definition.handler, ctx)

    async def _check_approval(self, call: ToolCall) -> None:
        """Verify approval for a tool that requires it."""
        if not self._approval_handler:
            raise ToolApprovalDenied(
                f"Tool '{call.name}' requires approval but no handler is configured"
            )
        approved = await self._approval_handler(call.name, call.arguments)
        if not approved:
            raise ToolApprovalDenied(f"Tool '{call.name}' was denied approval")

    async def _run_with_retries(
        self, call: ToolCall, handler: Any, ctx: ToolContext,
    ) -> ToolResult:
        """Run the handler with retry logic on failure."""
        last_error: Exception | None = None
        attempts = self._max_retries + 1
        for attempt in range(attempts):
            try:
                kwargs = dict(call.arguments)
                if _accepts_ctx(handler):
                    kwargs["_ctx"] = ctx
                content = await handler(**kwargs)
                return ToolResult(call_id=call.id, name=call.name, content=str(content))
            except ToolApprovalDenied:
                raise
            except InputRequired:
                raise
            except Exception as e:
                last_error = e
                if attempt < attempts - 1:
                    continue
        return ToolResult(
            call_id=call.id, name=call.name,
            content=f"Tool failed after {attempts} attempts: {last_error}",
            is_error=True,
        )


def _accepts_ctx(handler: Any) -> bool:
    """Check if a handler function accepts a _ctx parameter."""
    try:
        sig = inspect.signature(handler)
        return "_ctx" in sig.parameters
    except (ValueError, TypeError):
        return False
