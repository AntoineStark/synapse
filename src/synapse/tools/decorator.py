"""The @tool decorator for registering user-defined tools."""

from __future__ import annotations

from typing import Any


def tool(
    *,
    name: str | None = None,
    description: str | None = None,
    requires_approval: bool = False,
) -> Any:
    """Decorator that marks an async function as an agent tool.

    Usage::

        @tool(description="Search the web for a query")
        async def web_search(query: str) -> str:
            ...

    The function's docstring is used as the description if not provided.
    Parameters are inferred from type hints + defaults.
    """
    ...
