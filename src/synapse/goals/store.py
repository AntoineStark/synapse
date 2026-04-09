"""GoalStore — per-chat goal persistence."""

from __future__ import annotations

import json
from pathlib import Path

from synapse.types import Goal, GoalStatus


class GoalStore:
    """Manages per-chat goals, persisted as JSON in the chat directory.

    File layout: {root_dir}/chats/{chat_id}/goals.json
    """

    def __init__(self, root_dir: Path, chat_id: str) -> None:
        self._path = root_dir / "chats" / chat_id / "goals.json"

    def load(self) -> list[Goal]:
        """Load all goals for this chat."""
        if not self._path.exists():
            return []
        data = json.loads(self._path.read_text(encoding="utf-8"))
        return [
            Goal(id=g["id"], title=g["title"], status=GoalStatus(g["status"]))
            for g in data
        ]

    def save(self, goals: list[Goal]) -> None:
        """Overwrite goals for this chat."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        data = [
            {"id": g.id, "title": g.title, "status": g.status.value}
            for g in goals
        ]
        self._path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def set_goals(
        self, titles: list[str], completed: list[bool] | None = None,
    ) -> list[Goal]:
        """Replace all goals with a new list. Returns the new goals."""
        if completed is not None and len(completed) != len(titles):
            raise ValueError(
                f"completed list length ({len(completed)}) must match "
                f"titles length ({len(titles)})"
            )
        goals = []
        for i, title in enumerate(titles):
            status = GoalStatus.NOT_STARTED
            if completed and completed[i]:
                status = GoalStatus.COMPLETED
            goals.append(Goal(id=str(i + 1), title=title, status=status))
        self.save(goals)
        return goals

    def update(self, goal_id: str, status: GoalStatus) -> Goal:
        """Update a single goal's status. Returns the updated goal."""
        goals = self.load()
        for goal in goals:
            if goal.id == goal_id:
                goal.status = status
                self.save(goals)
                return goal
        raise KeyError(f"Goal '{goal_id}' not found")
