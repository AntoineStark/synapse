"""Tests for SubagentRunner."""

from __future__ import annotations


class TestSubagentRunner:
    async def test_subagent_returns_result(self) -> None:
        """Subagent runs and returns a ChatResult."""
        ...

    async def test_subagent_inherits_context(self) -> None:
        """Subagent has access to parent's project config and memory."""
        ...

    async def test_subagent_result_inserted_in_parent(self) -> None:
        """Subagent's output document appears in parent conversation."""
        ...

    async def test_subagent_trace_indented(self) -> None:
        """Subagent trace logs are indented under parent's section."""
        ...
