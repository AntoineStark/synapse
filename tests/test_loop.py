"""Tests for AgentLoop."""

from __future__ import annotations


class TestAgentLoop:
    async def test_simple_response_no_tools(self) -> None:
        """Model responds with text, no tool calls — single iteration."""
        ...

    async def test_tool_call_and_response(self) -> None:
        """Model calls a tool, gets result, then responds with text."""
        ...

    async def test_max_iterations_stops_loop(self) -> None:
        """Loop raises MaxIterationsError after hitting the limit."""
        ...

    async def test_multiple_tool_calls_in_one_turn(self) -> None:
        """Model requests multiple parallel tool calls in a single response."""
        ...
