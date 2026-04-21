"""Core data types used throughout synapse."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Role(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass
class ToolCall:
    """A single tool invocation requested by the model."""

    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class ToolResult:
    """The result of executing a tool call."""

    call_id: str
    name: str
    content: str
    is_error: bool = False


@dataclass
class ChatMessage:
    """A single message in a conversation."""

    role: Role
    content: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)
    tool_call_id: str | None = None
    name: str | None = None


@dataclass
class ToolDefinition:
    """Schema describing a tool the agent can call."""

    name: str
    description: str
    parameters: dict[str, Any]
    requires_approval: bool = False
    handler: Callable[..., Awaitable[str]] | None = None


@dataclass
class Usage:
    """Token usage for a single model call."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class ChatResult:
    """The result of an agent.chat() call."""

    content: str
    chat_id: str
    messages: list[ChatMessage] = field(default_factory=list)
    tool_calls_made: list[ToolCall] = field(default_factory=list)
    usage: Usage = field(default_factory=Usage)
    iterations: int = 0


class GoalStatus(str, Enum):
    NOT_STARTED = "not-started"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"


@dataclass
class Goal:
    """A single goal/todo item."""

    id: str
    title: str
    status: GoalStatus = GoalStatus.NOT_STARTED


class TraceLevel(str, Enum):
    MINIMAL = "minimal"
    CONVERSATION = "conversation"
    VERBOSE = "verbose"


class ChunkType(str, Enum):
    """Type of streaming chunk."""

    TOKEN = "token"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    INPUT_REQUEST = "input_request"
    DONE = "done"


@dataclass
class InputRequest:
    """A request for user input, yielded during streaming.

    The consumer should call :meth:`respond` with the user's answer.
    The stream resumes automatically after ``respond()`` is called.
    """

    prompt: str
    options: list[dict[str, Any]] | None = None
    _response: str | None = field(default=None, repr=False)

    def respond(self, answer: str) -> None:
        """Provide the user's answer and resume generation."""
        self._response = answer


@dataclass
class ChatChunk:
    """A single chunk in a streaming response."""

    type: ChunkType
    delta: str = ""
    tool_call: ToolCall | None = None
    tool_result: ToolResult | None = None
    input_request: InputRequest | None = None
    result: ChatResult | None = None
    agent_path: list[str] = field(default_factory=list)

    @property
    def final(self) -> bool:
        """True if this is the final chunk with the complete result."""
        return self.type == ChunkType.DONE
