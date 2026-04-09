"""Built-in goal/todo tools — create, update, list goals."""

from __future__ import annotations


async def goal_create(title: str) -> str:
    """Create a new goal/todo item."""
    ...


async def goal_update(goal_id: str, status: str) -> str:
    """Update the status of a goal. Status: not-started, in-progress, completed."""
    ...


async def goal_list() -> str:
    """List all goals for the current chat."""
    ...
