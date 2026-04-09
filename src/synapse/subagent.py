"""SubagentRunner — spawns a child agent and collects its output."""

from __future__ import annotations

from synapse.types import ChatResult, ToolDefinition


class SubagentRunner:
    """Runs a subagent: a short-lived agent instance with its own prompt.

    The subagent:
    - Gets an initial prompt describing its task.
    - Inherits context (project config, memory, tools) from the parent.
    - Can have a subset of the parent's tools.
    - Can create its own goals.
    - Returns a final document that is inserted back into the parent conversation.

    Trace logs are indented under the parent's trace.
    """

    async def run(
        self,
        prompt: str,
        tools: list[ToolDefinition] | None = None,
        parent_goal: str | None = None,
    ) -> ChatResult:
        """Run the subagent and return its result."""
        ...
