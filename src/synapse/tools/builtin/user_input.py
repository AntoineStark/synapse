"""Built-in ask_user tool — requests input from the end user."""

from __future__ import annotations

from typing import Any

from synapse.context import InputHandler


async def ask_user(
    prompt: str,
    options: list[dict[str, Any]] | None = None,
    *,
    _handler: InputHandler | None = None,
) -> str:
    """Ask the user a question and wait for their response.

    The framework injects `_handler` at call time — it is the async callback
    provided by the app developer. The tool call blocks until the user responds.
    """
    ...
