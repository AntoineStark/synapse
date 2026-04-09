"""LiteLLM model provider — wraps litellm.acompletion."""

from __future__ import annotations

from synapse.types import ChatMessage, ToolDefinition, Usage


class ModelProvider:
    """Sends messages to an LLM via LiteLLM and parses the response.

    Responsibilities:
    - Format ChatMessages into the LiteLLM/OpenAI messages format.
    - Attach tool definitions in OpenAI function-calling format.
    - Parse the response into ChatMessage + ToolCalls + Usage.
    - Support both streaming and non-streaming modes.
    """

    def __init__(self, model: str) -> None:
        self._model = model

    async def complete(
        self,
        messages: list[ChatMessage],
        tools: list[ToolDefinition] | None = None,
        stream: bool = False,
    ) -> tuple[ChatMessage, Usage]:
        """Send a completion request and return (assistant_message, usage)."""
        ...
