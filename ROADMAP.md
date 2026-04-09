# Synapse Roadmap

## Phase 1 — Foundation (current)
- [x] Project skeleton, packaging, CI-ready test setup
- [ ] Core types: `ChatMessage`, `ChatResult`, `ToolCall`, `ToolDefinition`
- [ ] `@tool` decorator and `ToolRegistry`
- [ ] LiteLLM model provider wrapper
- [ ] Agent loop: send → receive → tool call → repeat (with max iterations)
- [ ] `Agent.chat()` — single-turn async call with `ChatResult` return
- [ ] Chat history store (JSON on filesystem)
- [ ] Basic system prompt builder

## Phase 2 — Memory & Skills
- [ ] Project-scoped memory store (freeform text files)
- [ ] Chat-scoped memory store
- [ ] Built-in memory tools (read / write / list)
- [ ] Skill loader (load .md files from directory)
- [ ] System prompt assembly: base prompt + skills + memory summary
- [ ] Default skills shipped with package (base, task management, thinking)

## Phase 3 — Goals & Tracing
- [ ] Goal / todo system (simple list with status)
- [ ] Built-in goal tools (create / update / list)
- [ ] Trace logger: configurable verbosity, .md output
- [ ] Subagent tracing with proper indentation

## Phase 4 — Subagents & User Input
- [ ] Subagent runner: spawn child agent, collect final document, return to parent
- [ ] Built-in `ask_user` tool backed by developer-provided async callback
- [ ] Per-tool approval flag (`requires_approval=True`)
- [ ] Tool execution flow: autonomous → approval gate → execute → return

## Phase 5 — Context Management
- [ ] Context window tracking (token counting)
- [ ] Summarization strategy for old messages
- [ ] Helper methods: `agent.list_chats()`, `agent.get_history()`, `agent.delete_chat()`

## Phase 6 — Streaming & Polish
- [ ] Streaming mode: async generator yielding tokens
- [ ] Streaming mode: callback-based (`on_token`, `on_tool_call`)
- [ ] Sync wrapper for non-async usage
- [ ] Error recovery with configurable retries
- [ ] End-to-end integration tests with Ollama

## Phase 7 — Documentation & Release
- [ ] API reference docs
- [ ] Tutorial / quickstart guide
- [ ] PyPI publish workflow
