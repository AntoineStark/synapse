"""Tests for the goal/todo system."""

from __future__ import annotations


class TestGoals:
    async def test_create_goal(self) -> None:
        """Creating a goal returns a new Goal with NOT_STARTED status."""
        ...

    async def test_update_goal_status(self) -> None:
        """Updating a goal changes its status."""
        ...

    async def test_list_goals(self) -> None:
        """list returns all goals for the current chat."""
        ...

    async def test_invalid_status_raises(self) -> None:
        """Updating with an invalid status raises an error."""
        ...

    async def test_unknown_goal_id_raises(self) -> None:
        """Updating a nonexistent goal raises an error."""
        ...
