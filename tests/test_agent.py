"""Tests for the Agent class."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from synapse.agent import Agent
from synapse.tools.decorator import tool
from synapse.types import Role
from tests.conftest import TEST_MODEL


@tool(description="Add two numbers")
async def add(a: int, b: int) -> str:
    return str(a + b)


def _mock_response(content="ok"):
    """Create a mock LiteLLM response."""
    response = AsyncMock()
    response.choices = [AsyncMock(message=AsyncMock(content=content, tool_calls=None))]
    response.usage = AsyncMock(prompt_tokens=10, completion_tokens=5, total_tokens=15)
    return response


class TestAgentInit:
    def test_creates_with_minimal_config(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path / "data")
        assert agent._config.project == ""

    def test_creates_data_dir_on_init(self, tmp_path: Path) -> None:
        data_dir = tmp_path / "new-dir"
        Agent(model=TEST_MODEL, store_dir=data_dir)
        assert data_dir.exists()

    def test_registers_user_tools(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path, tools=[add])
        assert "add" in agent._registry.names

    def test_rejects_non_tool_functions(self, tmp_path: Path) -> None:
        async def not_a_tool(x: str) -> str:
            return x
        with pytest.raises(ValueError, match="not a @tool"):
            Agent(model=TEST_MODEL, store_dir=tmp_path, tools=[not_a_tool])

    def test_project_sets_subdirectory(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, project="myapp", store_dir=tmp_path)
        assert agent._config.root_dir == tmp_path / "myapp"

    def test_no_project_uses_store_dir_directly(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        assert agent._config.root_dir == tmp_path

    def test_system_prompt_built_once(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        prompt1 = agent._build_system_prompt()
        prompt2 = agent._build_system_prompt()
        assert prompt1 is prompt2  # same object, not rebuilt

    def test_builtin_tools_registered_by_default(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        assert "read_memory" in agent._registry.names
        assert "write_memory" in agent._registry.names
        assert "list_memories" in agent._registry.names
        assert "delete_memory" in agent._registry.names
        assert "list_chats" in agent._registry.names
        assert "load_chat" in agent._registry.names
        assert "create_goals" in agent._registry.names
        assert "update_goal" in agent._registry.names
        assert "list_goals" in agent._registry.names
        assert "ask_user" in agent._registry.names
        assert "run_subagent" in agent._registry.names

    def test_builtin_tools_disabled(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path, builtin_tools=False)
        assert "read_memory" not in agent._registry.names
        assert "create_goals" not in agent._registry.names
        assert "ask_user" not in agent._registry.names
        assert "run_subagent" not in agent._registry.names

    def test_builtin_tools_selective(self, tmp_path: Path) -> None:
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path, builtin_tools=["memory"])
        assert "read_memory" in agent._registry.names
        assert "write_memory" in agent._registry.names
        assert "list_chats" not in agent._registry.names
        assert "create_goals" not in agent._registry.names


class TestAgentChat:
    @patch("synapse.models.provider.litellm")
    async def test_chat_returns_chat_result(self, mock_litellm, tmp_path):
        mock_litellm.acompletion = AsyncMock(return_value=_mock_response("Hello!"))
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        result = await agent.chat("hi")
        assert result.content == "Hello!"
        assert result.chat_id

    @patch("synapse.models.provider.litellm")
    async def test_chat_generates_ulid_when_no_chat_id(self, mock_litellm, tmp_path):
        mock_litellm.acompletion = AsyncMock(return_value=_mock_response())
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        result = await agent.chat("test")
        assert len(result.chat_id) == 26  # ULID length

    @patch("synapse.models.provider.litellm")
    async def test_chat_persists_history(self, mock_litellm, tmp_path):
        mock_litellm.acompletion = AsyncMock(return_value=_mock_response("reply"))
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        await agent.chat("hello", chat_id="persist-test")
        history = await agent.get_history("persist-test")
        assert len(history) == 2  # user + assistant (system excluded)
        assert history[0].content == "hello"
        assert history[1].content == "reply"

    @patch("synapse.models.provider.litellm")
    async def test_chat_uses_provided_chat_id(self, mock_litellm, tmp_path):
        mock_litellm.acompletion = AsyncMock(return_value=_mock_response())
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        result = await agent.chat("test", chat_id="my-chat-id")
        assert result.chat_id == "my-chat-id"


class TestAgentHelpers:
    @patch("synapse.models.provider.litellm")
    async def test_list_chats_returns_ids(self, mock_litellm, tmp_path):
        mock_litellm.acompletion = AsyncMock(return_value=_mock_response())
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        await agent.chat("a", chat_id="chat-1")
        await agent.chat("b", chat_id="chat-2")
        chats = await agent.list_chats()
        assert set(chats) == {"chat-1", "chat-2"}

    @patch("synapse.models.provider.litellm")
    async def test_delete_chat_removes_data(self, mock_litellm, tmp_path):
        mock_litellm.acompletion = AsyncMock(return_value=_mock_response())
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        await agent.chat("test", chat_id="to-delete")
        await agent.delete_chat("to-delete")
        assert "to-delete" not in await agent.list_chats()

    @patch("synapse.models.provider.litellm")
    async def test_get_history_returns_messages(self, mock_litellm, tmp_path):
        mock_litellm.acompletion = AsyncMock(return_value=_mock_response("world"))
        agent = Agent(model=TEST_MODEL, store_dir=tmp_path)
        await agent.chat("hello", chat_id="hist-test")
        history = await agent.get_history("hist-test")
        assert len(history) >= 2
        assert history[0].role == Role.USER
