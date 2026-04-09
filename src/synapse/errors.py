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


class ChatNotFoundError(SynapseError):
    """Requested chat_id does not exist."""
