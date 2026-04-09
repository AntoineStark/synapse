"""Agent — the main public entry point for synapse."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from ulid import ULID

from synapse.context import ApprovalHandler, InputHandler, ProjectConfig, ToolContext
from synapse.history.store import HistoryStore
from synapse.loop import AgentLoop
from synapse.memory.store import MemoryStore
from synapse.models.provider import ModelProvider
from synapse.prompt import PromptBuilder
from synapse.skills.loader import SkillLoader
from synapse.tools.builtin import ALL_BUILTIN_TOOLS, BUILTIN_TOOL_GROUPS
from synapse.tools.executor import ToolExecutor
from synapse.tools.registry import ToolRegistry
from synapse.tracing.tracer import Tracer
from synapse.types import ChatChunk, ChatMessage, ChatResult, Role, TraceLevel


class Agent:
    """A configurable agent that can chat, use tools, remember, and spawn subagents.

    Usage::

        agent = Agent(
            model="ollama_chat/qwen3:14b",
            project="my-app",
            tools=[web_search],
        )
        result = await agent.chat("Hello!")
        print(result.content)
    """

    def __init__(
        self,
        model: str,
        project: str = "",
        store_dir: Path | str = ".synapse",
        tools: list[Any] | None = None,
        builtin_tools: bool | list[str] = True,
        skills_dir: Path | str | None = None,
        base_prompt: str | None = None,
        input_handler: InputHandler | None = None,
        approval_handler: ApprovalHandler | None = None,
        max_iterations: int = 25,
        max_retries: int = 2,
        trace_level: str = "conversation",
        thinking: bool | None = None,
    ) -> None:
        self._config = ProjectConfig(
            project=project,
            store_dir=Path(store_dir),
            model=model,
            skills_dir=Path(skills_dir) if skills_dir else None,
            max_iterations=max_iterations,
            max_retries=max_retries,
            trace_level=TraceLevel(trace_level),
        )
        self._config.root_dir.mkdir(parents=True, exist_ok=True)

        self._registry = ToolRegistry()
        self._register_builtin_tools(builtin_tools)
        self._register_tools(tools or [])

        self._provider = ModelProvider(model, thinking=thinking)
        self._executor = ToolExecutor(
            registry=self._registry,
            approval_handler=approval_handler,
            max_retries=max_retries,
        )
        self._history = HistoryStore(self._config.root_dir)
        self._memory = MemoryStore(self._config.root_dir)

        self._skill_loader = SkillLoader()
        self._prompt_builder = PromptBuilder(base_prompt)
        self._skills = self._load_skills()
        self._input_handler = input_handler
        self._system_prompt: str | None = None

    def _register_builtin_tools(self, builtin_tools: bool | list[str]) -> None:
        """Register built-in tools based on the builtin_tools setting."""
        if builtin_tools is False:
            return
        if builtin_tools is True:
            tools_to_register = ALL_BUILTIN_TOOLS
        else:
            tools_to_register = []
            for group_name in builtin_tools:
                group = BUILTIN_TOOL_GROUPS.get(group_name, [])
                tools_to_register.extend(group)
        for t in tools_to_register:
            defn = getattr(t, "__tool_definition__", None)
            if defn:
                self._registry.register(defn)

    def _register_tools(self, tools: list[Any]) -> None:
        """Register user-provided tools from @tool-decorated functions."""
        for t in tools:
            defn = getattr(t, "__tool_definition__", None)
            if defn is None:
                raise ValueError(f"'{t}' is not a @tool-decorated function")
            self._registry.register(defn)

    def _load_skills(self) -> list[Any]:
        """Load default + user skills."""
        skills = self._skill_loader.load_defaults()
        if self._config.skills_dir:
            skills.extend(self._skill_loader.load_directory(self._config.skills_dir))
        return skills

    def _build_system_prompt(self) -> str:
        """Build the system prompt once, then reuse it for the session."""
        if self._system_prompt is None:
            main_memory = self._memory.read_main() or None
            memory_files = self._memory.list_files() or None
            self._system_prompt = self._prompt_builder.build(
                skills=self._skills,
                main_memory=main_memory,
                memory_files=memory_files,
            )
        return self._system_prompt

    def _make_ctx(self, chat_id: str, user: str, metadata: dict[str, Any]) -> ToolContext:
        return ToolContext(
            chat_id=chat_id,
            root_dir=self._config.root_dir,
            project=self._config.project,
            user=user,
            metadata=metadata,
        )

    def _prepare_messages(
        self, chat_id: str, user_message: str,
    ) -> tuple[list[ChatMessage], bool]:
        """Load history, prepend system prompt, append new user message.

        Returns (messages, is_first_turn) — is_first_turn is True when
        there's no prior history (so the tracer can log the system prompt).
        """
        history = self._history.load(chat_id)
        is_first_turn = len(history) == 0
        system_prompt = self._build_system_prompt()
        messages = [ChatMessage(role=Role.SYSTEM, content=system_prompt)]
        messages.extend(history)
        messages.append(ChatMessage(role=Role.USER, content=user_message))
        return messages, is_first_turn

    async def chat(
        self,
        message: str,
        chat_id: str | None = None,
        user: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> ChatResult:
        """Send a message and get a complete response."""
        chat_id = chat_id or str(ULID())
        ctx = self._make_ctx(chat_id, user, metadata or {})
        messages, is_first_turn = self._prepare_messages(chat_id, message)
        tracer = Tracer(
            self._config.root_dir, chat_id, self._config.trace_level,
        )

        loop = AgentLoop(
            provider=self._provider,
            registry=self._registry,
            executor=self._executor,
            max_iterations=self._config.max_iterations,
            tracer=tracer,
        )
        if is_first_turn:
            tracer.log_system_prompt(messages[0].content or "")
        tracer.log_message(messages[-1])  # log user message
        result = await loop.run(messages, ctx)
        result.chat_id = chat_id
        self._history.save(chat_id, _without_system(result.messages))
        return result

    async def stream(
        self,
        message: str,
        chat_id: str | None = None,
        user: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> AsyncIterator[ChatChunk]:
        """Send a message and stream the response.

        Yields ChatChunk objects. The last chunk has ``.final == True``.
        """
        chat_id = chat_id or str(ULID())
        ctx = self._make_ctx(chat_id, user, metadata or {})
        messages, is_first_turn = self._prepare_messages(chat_id, message)
        tracer = Tracer(
            self._config.root_dir, chat_id, self._config.trace_level,
        )

        loop = AgentLoop(
            provider=self._provider,
            registry=self._registry,
            executor=self._executor,
            max_iterations=self._config.max_iterations,
            tracer=tracer,
        )
        if is_first_turn:
            tracer.log_system_prompt(messages[0].content or "")
        tracer.log_message(messages[-1])  # log user message
        async for chunk in loop.stream(messages, ctx):
            if chunk.final and chunk.result:
                chunk.result.chat_id = chat_id
                self._history.save(chat_id, _without_system(chunk.result.messages))
            yield chunk

    async def list_chats(self) -> list[str]:
        """List all chat IDs for this project."""
        return self._history.list_chats()

    async def get_history(self, chat_id: str) -> list[ChatMessage]:
        """Get the full message history for a chat."""
        return self._history.load(chat_id)

    async def delete_chat(self, chat_id: str) -> None:
        """Delete a chat and all its associated data."""
        self._history.delete(chat_id)


def _without_system(messages: list[ChatMessage]) -> list[ChatMessage]:
    """Filter out system messages before persisting."""
    return [m for m in messages if m.role != Role.SYSTEM]
