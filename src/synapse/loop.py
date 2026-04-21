"""Agent loop — the core send -> receive -> tool-call -> repeat cycle."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

from synapse.context import ToolContext
from synapse.errors import InputRequired, MaxIterationsError, ModelError, ToolApprovalDenied
from synapse.models.provider import ModelProvider
from synapse.tools.executor import ToolExecutor
from synapse.tools.registry import ToolRegistry
from synapse.tracing.tracer import Tracer
from synapse.types import (
    ChatChunk,
    ChatMessage,
    ChatResult,
    ChunkType,
    InputRequest,
    Role,
    ToolCall,
    ToolResult,
    Usage,
)


class AgentLoop:
    """Runs the agent loop for a single chat turn."""

    def __init__(
        self,
        provider: ModelProvider,
        registry: ToolRegistry,
        executor: ToolExecutor,
        max_iterations: int = 25,
        tracer: Tracer | None = None,
    ) -> None:
        self._provider = provider
        self._registry = registry
        self._executor = executor
        self._max_iterations = max_iterations
        self._tracer = tracer

    async def run(
        self, messages: list[ChatMessage], ctx: ToolContext,
    ) -> ChatResult:
        """Run the agent loop (non-streaming) and return the final result."""
        all_tool_calls: list[ToolCall] = []
        total_usage = Usage()
        tools = list(self._registry._tools.values()) or None
        seen_calls: set[str] = set()

        if self._tracer:
            self._tracer.log_start()

        for iteration in range(self._max_iterations):
            assistant_msg, usage = await self._provider.complete(messages, tools)
            _accumulate_usage(total_usage, usage)
            messages.append(assistant_msg)

            if self._tracer:
                self._tracer.log_message(assistant_msg)

            if not assistant_msg.tool_calls:
                if self._tracer:
                    self._tracer.log_end(
                        iteration + 1,
                        _usage_str(total_usage),
                    )
                return ChatResult(
                    content=assistant_msg.content or "",
                    chat_id=ctx.chat_id,
                    messages=list(messages),
                    tool_calls_made=all_tool_calls,
                    usage=total_usage,
                    iterations=iteration + 1,
                )

            all_tool_calls.extend(assistant_msg.tool_calls)
            for tc in assistant_msg.tool_calls:
                if self._tracer:
                    self._tracer.log_tool_call(tc)
                result = _check_duplicate(tc, seen_calls)
                if result is None:
                    result = await _execute_safe(self._executor, tc, ctx)
                if self._tracer:
                    self._tracer.log_tool_result(result)
                messages.append(
                    ChatMessage(
                        role=Role.TOOL,
                        content=result.content,
                        tool_call_id=result.call_id,
                        name=result.name,
                    )
                )

        if self._tracer:
            self._tracer.log_error(
                f"Agent loop exceeded {self._max_iterations} iterations"
            )
        raise MaxIterationsError(
            f"Agent loop exceeded {self._max_iterations} iterations"
        )

    async def stream(
        self, messages: list[ChatMessage], ctx: ToolContext,
    ) -> AsyncIterator[ChatChunk]:
        """Run the agent loop with streaming, yielding ChatChunk objects."""
        all_tool_calls: list[ToolCall] = []
        total_usage = Usage()
        tools = list(self._registry._tools.values()) or None
        seen_calls: set[str] = set()

        if self._tracer:
            self._tracer.log_start()

        for iteration in range(self._max_iterations):
            assistant_msg = None

            async for delta in self._provider.stream(messages, tools):
                if delta.text:
                    yield ChatChunk(type=ChunkType.TOKEN, delta=delta.text)
                if delta.finished:
                    assistant_msg = delta.message
                    _accumulate_usage(total_usage, delta.usage)

            if assistant_msg is None:
                if self._tracer:
                    self._tracer.log_error("Model stream ended without completing")
                raise ModelError("Model stream ended without completing")

            if assistant_msg.content is None and not assistant_msg.tool_calls:
                # end of reply
                return

            messages.append(assistant_msg)

            if self._tracer:
                self._tracer.log_message(assistant_msg)

            if not assistant_msg.tool_calls:
                if self._tracer:
                    self._tracer.log_end(
                        iteration + 1,
                        _usage_str(total_usage),
                    )
                yield ChatChunk(
                    type=ChunkType.DONE,
                    result=ChatResult(
                        content=assistant_msg.content or "",
                        chat_id=ctx.chat_id,
                        messages=list(messages),
                        tool_calls_made=all_tool_calls,
                        usage=total_usage,
                        iterations=iteration + 1,
                    ),
                )
                return

            all_tool_calls.extend(assistant_msg.tool_calls)
            for tc in assistant_msg.tool_calls:
                if self._tracer:
                    self._tracer.log_tool_call(tc)
                yield ChatChunk(type=ChunkType.TOOL_CALL, tool_call=tc)
                result = _check_duplicate(tc, seen_calls)
                if result is None:
                    try:
                        result = await self._executor.execute(tc, ctx)
                    except InputRequired as req:
                        # Yield an input request and wait for the consumer
                        request = InputRequest(
                            prompt=req.prompt, options=req.options,
                        )
                        yield ChatChunk(
                            type=ChunkType.INPUT_REQUEST,
                            input_request=request,
                        )
                        # After yield, consumer should have called respond()
                        answer = request._response or "No response provided."
                        result = ToolResult(
                            call_id=tc.id, name=tc.name, content=answer,
                        )
                    except ToolApprovalDenied as e:
                        result = ToolResult(
                            call_id=tc.id, name=tc.name,
                            content=str(e), is_error=True,
                        )
                if self._tracer:
                    self._tracer.log_tool_result(result)
                # Forward any subagent chunks collected during tool execution
                for sub_chunk in ctx.metadata.pop("_subagent_chunks", []):
                    yield sub_chunk
                yield ChatChunk(type=ChunkType.TOOL_RESULT, tool_result=result)
                messages.append(
                    ChatMessage(
                        role=Role.TOOL,
                        content=result.content,
                        tool_call_id=result.call_id,
                        name=result.name,
                    )
                )

        if self._tracer:
            self._tracer.log_error(
                f"Agent loop exceeded {self._max_iterations} iterations"
            )
        raise MaxIterationsError(
            f"Agent loop exceeded {self._max_iterations} iterations"
        )


def _accumulate_usage(total: Usage, new: Usage) -> None:
    """Add new usage onto the running total."""
    total.prompt_tokens += new.prompt_tokens
    total.completion_tokens += new.completion_tokens
    total.total_tokens += new.total_tokens


def _check_duplicate(tc: ToolCall, seen: set[str]) -> ToolResult | None:
    """Return an error ToolResult if this call was already made, else None."""
    key = f"{tc.name}:{json.dumps(tc.arguments, sort_keys=True)}"
    if key in seen:
        return ToolResult(
            call_id=tc.id,
            name=tc.name,
            content=(
                "Duplicate tool call skipped — you already called this tool "
                "with identical arguments. Use the previous result and do not immediatly retry, "
                "do some thinking or call a different tool instead."
            ),
            is_error=True,
        )
    seen.add(key)
    return None


def _usage_str(usage: Usage) -> str:
    """Format usage as a human-readable string."""
    if usage.total_tokens == 0:
        return ""
    return f"{usage.prompt_tokens} in / {usage.completion_tokens} out"


async def _execute_safe(
    executor: ToolExecutor, tc: ToolCall, ctx: ToolContext,
) -> ToolResult:
    """Execute a tool call, catching InputRequired and ToolApprovalDenied.

    In non-streaming mode (``run()``), these exceptions become error results
    so the model can continue gracefully.
    """
    try:
        return await executor.execute(tc, ctx)
    except InputRequired:
        return ToolResult(
            call_id=tc.id, name=tc.name,
            content="User input is not available in non-streaming mode.",
            is_error=True,
        )
    except ToolApprovalDenied as e:
        return ToolResult(
            call_id=tc.id, name=tc.name,
            content=str(e), is_error=True,
        )
