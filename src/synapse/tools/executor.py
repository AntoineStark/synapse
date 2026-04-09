"""ToolExecutor — runs tool calls with approval gates and error handling."""

from __future__ import annotations

from synapse.context import ApprovalHandler
from synapse.tools.registry import ToolRegistry
from synapse.types import ToolCall, ToolResult


class ToolExecutor:
    """Executes tool calls requested by the model.

    Handles:
    - Looking up the handler from the registry.
    - Checking the approval gate for tools that require it.
    - Catching errors and wrapping them as ToolResult(is_error=True).
    - Retry logic (up to max_retries).
    """

    def __init__(
        self,
        registry: ToolRegistry,
        approval_handler: ApprovalHandler | None = None,
        max_retries: int = 2,
    ) -> None:
        self._registry = registry
        self._approval_handler = approval_handler
        self._max_retries = max_retries

    async def execute(self, call: ToolCall) -> ToolResult:
        """Execute a single tool call and return the result."""
        ...
