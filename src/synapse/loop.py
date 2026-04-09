"""Agent loop — the core send → receive → tool-call → repeat cycle."""

from __future__ import annotations

from synapse.models.provider import ModelProvider
from synapse.tools.executor import ToolExecutor
from synapse.tools.registry import ToolRegistry
from synapse.tracing.tracer import Tracer
from synapse.types import ChatMessage, ChatResult


class AgentLoop:
    """Runs the agent loop for a single chat turn.

    Steps per iteration:
    1. Send messages + tool definitions to the model.
    2. Receive assistant response.
    3. If the response contains tool calls, execute them all.
    4. Append tool results to messages.
    5. Repeat from step 1 until the model stops calling tools or max_iterations.
    """

    def __init__(
        self,
        provider: ModelProvider,
        registry: ToolRegistry,
        executor: ToolExecutor,
        tracer: Tracer | None = None,
        max_iterations: int = 25,
    ) -> None:
        self._provider = provider
        self._registry = registry
        self._executor = executor
        self._tracer = tracer
        self._max_iterations = max_iterations

    async def run(self, messages: list[ChatMessage]) -> ChatResult:
        """Run the agent loop and return the final result."""
        ...
