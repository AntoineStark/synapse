"""Built-in ask_user tool — requests input from the end user.

When called, this tool raises :class:`InputRequired`, which the agent loop
catches during streaming.  The loop yields an ``INPUT_REQUEST`` chunk so
the consumer can call ``respond()`` and resume generation.

In non-streaming mode (``AgentLoop.run``), the exception is caught and
converted to an error tool result.
"""

from __future__ import annotations

from typing import Any

from synapse.errors import InputRequired
from synapse.tools.decorator import tool


@tool(
    name="ask_user",
    description=(
        "Ask the user a question and wait for their response. "
        "Use this when you need clarification or a decision from the user. "
        "Optionally provide a list of options (each with 'label' and optional 'description')."
    ),
)
async def ask_user(
    prompt: str,
    options: list[dict[str, Any]] | None = None,
) -> str:
    """Ask the user a question. Raises InputRequired for the loop to handle."""
    raise InputRequired(prompt=prompt, options=options)
