"""Tests for the goal/todo system."""

from __future__ import annotations

from pathlib import Path

import pytest

from synapse.context import ToolContext
from synapse.goals.store import GoalStore
from synapse.tools.builtin.goals import create_goals, list_goals, update_goal
from synapse.types import GoalStatus


def _ctx(tmp_path: Path, chat_id: str = "test-chat") -> ToolContext:
    return ToolContext(
        chat_id=chat_id,
        root_dir=tmp_path,
        project="",
        user="tester",
        metadata={},
    )


class TestGoalStore:
    def test_set_goals_creates_list(self, tmp_path: Path) -> None:
        store = GoalStore(tmp_path, "c1")
        goals = store.set_goals(["A", "B", "C"])
        assert len(goals) == 3
        assert goals[0].id == "1"
        assert goals[0].title == "A"
        assert goals[0].status == GoalStatus.NOT_STARTED

    def test_set_goals_with_completed(self, tmp_path: Path) -> None:
        store = GoalStore(tmp_path, "c1")
        goals = store.set_goals(["A", "B", "C"], [True, False, True])
        assert goals[0].status == GoalStatus.COMPLETED
        assert goals[1].status == GoalStatus.NOT_STARTED
        assert goals[2].status == GoalStatus.COMPLETED

    def test_set_goals_replaces_existing(self, tmp_path: Path) -> None:
        store = GoalStore(tmp_path, "c1")
        store.set_goals(["A", "B"])
        store.set_goals(["X", "Y", "Z"])
        goals = store.load()
        assert len(goals) == 3
        assert goals[0].title == "X"

    def test_set_goals_mismatched_completed_raises(self, tmp_path: Path) -> None:
        store = GoalStore(tmp_path, "c1")
        with pytest.raises(ValueError, match="completed list length"):
            store.set_goals(["A", "B"], [True])

    def test_update_goal_status(self, tmp_path: Path) -> None:
        store = GoalStore(tmp_path, "c1")
        store.set_goals(["A", "B"])
        goal = store.update("1", GoalStatus.IN_PROGRESS)
        assert goal.status == GoalStatus.IN_PROGRESS
        reloaded = store.load()
        assert reloaded[0].status == GoalStatus.IN_PROGRESS
        assert reloaded[1].status == GoalStatus.NOT_STARTED

    def test_update_nonexistent_goal_raises(self, tmp_path: Path) -> None:
        store = GoalStore(tmp_path, "c1")
        store.set_goals(["A"])
        with pytest.raises(KeyError, match="99"):
            store.update("99", GoalStatus.COMPLETED)

    def test_load_empty(self, tmp_path: Path) -> None:
        store = GoalStore(tmp_path, "c1")
        assert store.load() == []

    def test_persistence_across_instances(self, tmp_path: Path) -> None:
        GoalStore(tmp_path, "c1").set_goals(["A", "B"])
        goals = GoalStore(tmp_path, "c1").load()
        assert len(goals) == 2

    def test_different_chats_isolated(self, tmp_path: Path) -> None:
        GoalStore(tmp_path, "c1").set_goals(["A"])
        GoalStore(tmp_path, "c2").set_goals(["X", "Y"])
        assert len(GoalStore(tmp_path, "c1").load()) == 1
        assert len(GoalStore(tmp_path, "c2").load()) == 2


class TestGoalTools:
    async def test_create_goals_tool(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await create_goals(titles=["Setup", "Build", "Test"], _ctx=ctx)
        assert "Created 3 goals" in result
        assert "Setup" in result

    async def test_create_goals_with_completed(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await create_goals(
            titles=["Done", "Todo"], completed=[True, False], _ctx=ctx,
        )
        assert "[x]" in result
        assert "[ ]" in result

    async def test_list_goals_empty(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        result = await list_goals(_ctx=ctx)
        assert "No goals" in result

    async def test_list_goals_with_data(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await create_goals(titles=["A", "B"], _ctx=ctx)
        result = await list_goals(_ctx=ctx)
        assert "A" in result
        assert "B" in result

    async def test_update_goal_tool(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await create_goals(titles=["A", "B"], _ctx=ctx)
        result = await update_goal(goal_id=1, status="in-progress", _ctx=ctx)
        assert "in-progress" in result

    async def test_update_goal_invalid_status(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await create_goals(titles=["A"], _ctx=ctx)
        result = await update_goal(goal_id=1, status="bogus", _ctx=ctx)
        assert "Invalid status" in result

    async def test_update_goal_not_found(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await create_goals(titles=["A"], _ctx=ctx)
        result = await update_goal(goal_id=99, status="completed", _ctx=ctx)
        assert "not found" in result

    async def test_list_shows_in_progress_marker(self, tmp_path: Path) -> None:
        ctx = _ctx(tmp_path)
        await create_goals(titles=["A"], _ctx=ctx)
        await update_goal(goal_id=1, status="in-progress", _ctx=ctx)
        result = await list_goals(_ctx=ctx)
        assert "[-]" in result
