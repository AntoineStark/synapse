"""Built-in run_subagent tool — spawns a child agent for a focused sub-task."""

from __future__ import annotations

from synapse.context import ToolContext
from synapse.tools.decorator import tool


@tool(
    name="run_subagent",
    description=(
        "Spawn a subagent to handle a focused sub-task. The subagent inherits "
        "ALL tools and conversation context by default, including the ability "
        "to spawn its own subagents. It runs autonomously and returns its "
        "final answer. Use this to delegate complex subtasks that benefit "
        "from a fresh, focused approach. Only pass tool_names if you want to "
        "RESTRICT the subagent to a specific subset of tools."
    ),
)
async def run_subagent(
    prompt: str,
    tool_names: list[str] | None = None,
    *,
    _ctx: ToolContext,
) -> str:
    """Spawn a subagent. The factory is injected via ctx.metadata by Agent."""
    factory = _ctx.metadata.get("_subagent_factory")
    if not factory:
        return "Error: Subagent spawning is not available in this context."
    result, chunks = await factory(prompt, tool_names)
    # Store collected chunks so the parent loop can forward them
    _ctx.metadata["_subagent_chunks"] = chunks
    return result.content
