"""ToolRegistry — collects and looks up tool definitions."""

from __future__ import annotations

from synapse.types import ToolDefinition


class ToolRegistry:
    """Manages all registered tools (user-defined + built-in).

    Responsibilities:
    - Store ToolDefinition objects by name.
    - Generate the tools list in OpenAI function-calling format for LiteLLM.
    - Look up a handler by tool name when the model requests a call.
    """

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, definition: ToolDefinition) -> None:
        """Register a tool definition."""
        ...

    def get(self, name: str) -> ToolDefinition | None:
        """Look up a tool by name."""
        ...

    def to_openai_format(self) -> list[dict]:
        """Convert all tools to the OpenAI function-calling schema."""
        ...

    @property
    def names(self) -> list[str]:
        """List all registered tool names."""
        ...
