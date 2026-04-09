"""Agent — the main public entry point for synapse."""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable
from pathlib import Path
from typing import Any

from synapse.context import ApprovalHandler, InputHandler
from synapse.types import ChatMessage, ChatResult


class Agent:
    """A configurable agent that can chat, use tools, remember, and spawn subagents.

    Usage::

        agent = Agent(
            project="my-app",
            data_dir=Path("./data"),
            model="ollama/qwen3:14b",
            tools=[web_search, file_reader],
            input_handler=my_input_callback,
        )

        result = await agent.chat(
            "What's the weather?",
            chat_id="conv-123",
            user="alice",
        )
        print(result.content)
    """

    def __init__(
        self,
        project: str,
        data_dir: Path | str = ".synapse-data",
        model: str = "ollama/qwen3:14b",
        tools: list[Any] | None = None,
        skills_dir: Path | str | None = None,
        base_prompt: str | None = None,
        input_handler: InputHandler | None = None,
        approval_handler: ApprovalHandler | None = None,
        max_iterations: int = 25,
        max_retries: int = 2,
        trace_level: str = "conversation",
    ) -> None:
        ...

    async def chat(
        self,
        message: str,
        chat_id: str | None = None,
        user: str = "",
        stream: bool = False,
        on_token: Callable[[str], Awaitable[None]] | None = None,
        on_tool_call: Callable[[dict], Awaitable[None]] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> ChatResult | AsyncIterator[str]:
        """Send a message and get a response.

        Args:
            message: The user's message text.
            chat_id: Conversation ID. Auto-generated (ULID) if omitted.
            user: Optional user identifier.
            stream: If True, return an async iterator yielding tokens.
            on_token: Callback fired for each token (alternative to stream).
            on_tool_call: Callback fired when the agent calls a tool.
            metadata: Arbitrary per-call metadata available to tools.

        Returns:
            ChatResult when stream=False, AsyncIterator[str] when stream=True.
        """
        ...

    async def list_chats(self) -> list[str]:
        """List all chat IDs for this project."""
        ...

    async def get_history(self, chat_id: str) -> list[ChatMessage]:
        """Get the full message history for a chat."""
        ...

    async def delete_chat(self, chat_id: str) -> None:
        """Delete a chat and all its associated data."""
        ...
