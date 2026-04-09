"""Synapse — a framework for building smart agents with MCP tools, memory, and skills."""

__version__ = "0.1.0"

from synapse.agent import Agent as Agent
from synapse.tools.decorator import tool as tool
from synapse.types import ChatChunk as ChatChunk
from synapse.types import ChatMessage as ChatMessage
from synapse.types import ChatResult as ChatResult
from synapse.types import ChunkType as ChunkType
