"""SubagentRunner — spawns a child agent loop and collects its output."""

from __future__ import annotations

from collections.abc import AsyncIterator

from synapse.context import ToolContext
from synapse.loop import AgentLoop
from synapse.models.provider import ModelProvider
from synapse.tools.executor import ToolExecutor
from synapse.tools.registry import ToolRegistry
from synapse.tracing.tracer import Tracer
from synapse.types import ChatChunk, ChatMessage, ChatResult, Role


class SubagentRunner:
    """Runs a subagent: a short-lived agent loop with its own prompt.

    The subagent:
    - Gets the parent's system prompt and conversation history as context.
    - Inherits tools from the parent (optionally filtered by name).
    - Returns a ChatResult whose content is inserted into the parent conversation.
    - Trace output is indented under the parent's trace.
    """

    def __init__(
        self,
        provider: ModelProvider,
        registry: ToolRegistry,
        approval_handler: object | None = None,
        system_prompt: str = "",
        max_iterations: int = 15,
        max_retries: int = 2,
    ) -> None:
        self._provider = provider
        self._registry = registry
        self._approval_handler = approval_handler
        self._system_prompt = system_prompt
        self._max_iterations = max_iterations
        self._max_retries = max_retries

    def _prepare(
        self,
        prompt: str,
        parent_messages: list[ChatMessage],
        tool_names: list[str] | None,
        tracer: Tracer | None,
    ) -> tuple[ToolRegistry, ToolExecutor, Tracer | None, list[ChatMessage]]:
        """Shared setup for both run() and stream()."""
        registry = self._registry.filter(tool_names) if tool_names is not None else self._registry
        executor = ToolExecutor(
            registry=registry,
            approval_handler=self._approval_handler,
            max_retries=self._max_retries,
        )
        sub_tracer = tracer.subagent_tracer(prompt[:60]) if tracer else None
        messages: list[ChatMessage] = [
            ChatMessage(role=Role.SYSTEM, content=self._system_prompt),
        ]
        for msg in parent_messages:
            if msg.role != Role.SYSTEM:
                messages.append(msg)
        messages.append(ChatMessage(role=Role.USER, content=prompt))
        return registry, executor, sub_tracer, messages

    async def run(
        self,
        prompt: str,
        parent_messages: list[ChatMessage],
        ctx: ToolContext,
        tool_names: list[str] | None = None,
        tracer: Tracer | None = None,
    ) -> ChatResult:
        """Run the subagent (non-streaming) and return its result."""
        registry, executor, sub_tracer, messages = self._prepare(
            prompt, parent_messages, tool_names, tracer,
        )
        loop = AgentLoop(
            provider=self._provider, registry=registry, executor=executor,
            max_iterations=self._max_iterations, tracer=sub_tracer,
        )
        return await loop.run(messages, ctx)

    async def stream(
        self,
        prompt: str,
        parent_messages: list[ChatMessage],
        ctx: ToolContext,
        tool_names: list[str] | None = None,
        tracer: Tracer | None = None,
    ) -> AsyncIterator[ChatChunk]:
        """Run the subagent with streaming, yielding ChatChunk objects."""
        registry, executor, sub_tracer, messages = self._prepare(
            prompt, parent_messages, tool_names, tracer,
        )
        loop = AgentLoop(
            provider=self._provider, registry=registry, executor=executor,
            max_iterations=self._max_iterations, tracer=sub_tracer,
        )
        async for chunk in loop.stream(messages, ctx):
            yield chunk
