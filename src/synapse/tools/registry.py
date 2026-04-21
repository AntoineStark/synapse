"""ToolRegistry — collects and looks up tool definitions."""

from __future__ import annotations

from typing import Any

from synapse.types import ToolDefinition


class ToolRegistry:
    """Manages all registered tools (user-defined + built-in)."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, definition: ToolDefinition) -> None:
        """Register a tool definition. Raises on duplicate names."""
        if definition.name in self._tools:
            raise ValueError(f"Tool '{definition.name}' is already registered")
        self._tools[definition.name] = definition

    def get(self, name: str) -> ToolDefinition | None:
        """Look up a tool by name."""
        return self._tools.get(name)

    def filter(self, names: list[str]) -> ToolRegistry:
        """Create a new registry containing only the named tools."""
        filtered = ToolRegistry()
        for name in names:
            defn = self._tools.get(name)
            if defn:
                filtered.register(defn)
        return filtered

    def to_openai_format(self) -> list[dict[str, Any]]:
        """Convert all tools to the OpenAI function-calling schema."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                },
            }
            for t in self._tools.values()
        ]

    @property
    def names(self) -> list[str]:
        """List all registered tool names."""
        return list(self._tools.keys())

    def __len__(self) -> int:
        return len(self._tools)
