# Synapse

A plug-and-play framework for building smart agents with MCP tools, memory, skills, and subagents.

## Quick Start

```python
from synapse import Agent

agent = Agent(
    project="my-app",
    model="ollama_chat/qwen3:14b",  # or any LiteLLM-supported model
)

result = await agent.chat("What can you help me with?")
print(result.content)
```

## Features

- **Tool system** — register tools with `@tool`, the agent calls them autonomously
- **Memory** — project-scoped and chat-scoped freeform text memories
- **Skills** — markdown files that shape agent behavior
- **Goals** — built-in todo/task tracking the agent manages itself
- **Subagents** — spawn focused child agents that return results to the parent
- **User input** — built-in `ask_user` tool backed by your async callback
- **Tracing** — configurable trace logs (.md files) for debugging
- **Streaming** — async generator or callback-based token streaming
- **Multi-model** — any LiteLLM-supported model (Ollama, OpenAI, Anthropic, etc.)

## Installation

```bash
uv add synapse
```

## Development

```bash
git clone <repo-url>
cd synapse
uv sync --dev
uv run pytest
```

### Playground

```bash
./playground/setup.sh    # Installs Ollama + model + deps
ollama serve             # Start Ollama in another terminal
uv run python playground/example.py
```

## Architecture

See [ROADMAP.md](ROADMAP.md) for the implementation plan.

```
src/synapse/
├── agent.py              # Agent — main entry point
├── loop.py               # AgentLoop — send/receive/tool-call cycle
├── types.py              # Core data types
├── context.py            # ProjectConfig, ChatContext
├── prompt.py             # PromptBuilder — system prompt assembly
├── errors.py             # Custom exceptions
├── subagent.py           # SubagentRunner
├── tools/
│   ├── decorator.py      # @tool decorator
│   ├── registry.py       # ToolRegistry
│   ├── executor.py       # ToolExecutor
│   └── builtin/          # Built-in tools (memory, goals, ask_user)
├── models/
│   └── provider.py       # LiteLLM wrapper
├── memory/
│   └── store.py          # MemoryStore (freeform text files)
├── history/
│   └── store.py          # HistoryStore (JSON chat history)
├── skills/
│   └── loader.py         # SkillLoader (.md files)
├── tracing/
│   └── tracer.py         # Trace logger
└── default_skills/       # Built-in .md skills
```

## License

MIT
