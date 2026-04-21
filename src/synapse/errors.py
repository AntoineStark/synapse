"""Custom exception types for synapse."""

from __future__ import annotations


class SynapseError(Exception):
    """Base exception for all synapse errors."""


class MaxIterationsError(SynapseError):
    """Agent loop exceeded the maximum number of iterations."""


class ToolExecutionError(SynapseError):
    """A tool call failed during execution."""


class ToolApprovalDenied(SynapseError):
    """A tool call requiring approval was denied."""


class ModelError(SynapseError):
    """The model provider returned an error or stream ended unexpectedly."""


class InputRequired(SynapseError):
    """Raised by the ask_user tool to pause execution and request user input.

    This exception is caught by the agent loop's ``stream()`` method, which
    yields an INPUT_REQUEST chunk.  In ``run()`` (non-streaming), it is
    converted to an error tool result.
    """

    def __init__(self, prompt: str, options: list[dict] | None = None) -> None:
        super().__init__(prompt)
        self.prompt = prompt
        self.options = options


class ChatNotFoundError(SynapseError):
    """Requested chat_id does not exist."""
