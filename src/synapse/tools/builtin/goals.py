"""Built-in goal tools — create, update, list goals for the current chat."""

from __future__ import annotations

from synapse.context import ToolContext
from synapse.goals.store import GoalStore
from synapse.tools.decorator import tool
from synapse.types import GoalStatus


@tool(
    name="create_goals",
    description=(
        "Create a list of goals/todos for the current task. "
        "Replaces any existing goals. Pass a list of title strings. "
        "Optionally pass a completed list (same length) of booleans "
        "to mark some as already done."
    ),
)
async def create_goals(
    titles: list[str],
    completed: list[bool] | None = None,
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """Create goals, replacing any existing ones."""
    store = GoalStore(_ctx.root_dir, _ctx.chat_id)
    goals = store.set_goals(titles, completed)
    lines = []
    for g in goals:
        mark = "x" if g.status == GoalStatus.COMPLETED else " "
        lines.append(f"  {g.id}. [{mark}] {g.title}")
    return f"Created {len(goals)} goals:\n" + "\n".join(lines)


@tool(
    name="update_goal",
    description=(
        "Update the status of a single goal by its ID. "
        "Status must be one of: 'not-started', 'in-progress', 'completed'."
    ),
)
async def update_goal(
    goal_id: int,
    status: str,
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """Update a goal's status."""
    try:
        goal_status = GoalStatus(status)
    except ValueError:
        valid = ", ".join(s.value for s in GoalStatus)
        return f"Invalid status '{status}'. Must be one of: {valid}"
    store = GoalStore(_ctx.root_dir, _ctx.chat_id)
    try:
        goal = store.update(str(goal_id), goal_status)
    except KeyError:
        return f"Goal {goal_id} not found."
    return f"Goal {goal.id} '{goal.title}' → {goal.status.value}"


@tool(
    name="list_goals",
    description="List all goals/todos for the current chat.",
)
async def list_goals(
    _ctx: ToolContext = None,  # type: ignore[assignment]
) -> str:
    """List all goals."""
    store = GoalStore(_ctx.root_dir, _ctx.chat_id)
    goals = store.load()
    if not goals:
        return "No goals set."
    lines = []
    for g in goals:
        mark = "x" if g.status == GoalStatus.COMPLETED else " "
        if g.status == GoalStatus.IN_PROGRESS:
            mark = "-"
        lines.append(f"  {g.id}. [{mark}] {g.title}")
    return "\n".join(lines)
