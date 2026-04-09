# Synapse Roadmap

## Phase 1 — Foundation ✅
- [x] Project skeleton, packaging, CI-ready test setup
- [x] Core types: `ChatMessage`, `ChatResult`, `ToolCall`, `ToolDefinition`, `ChatChunk`
- [x] `@tool` decorator with MCP-style schema inference and `ToolRegistry`
- [x] LiteLLM model provider wrapper (complete + stream)
- [x] Agent loop: send → receive → tool call → repeat (with max iterations)
- [x] `Agent.chat()` — single-turn async call with `ChatResult` return
- [x] `Agent.stream()` — async iterator yielding `ChatChunk` objects
- [x] Chat history store (JSON on filesystem)
- [x] System prompt builder with skills injection
- [x] Skill loader (load .md files from directory + defaults)
- [x] Default skills shipped with package (base, task management, thinking)
- [x] `ToolExecutor` with approval gates and retries
- [x] Helper methods: `list_chats()`, `get_history()`, `delete_chat()`
- [x] Rich-powered playground CLI
- [x] Model-agnostic: no hardcoded model defaults, user must specify

## Phase 2 — Memory & Storage as Tools
- [ ] Project-scoped memory store (freeform text files)
- [ ] Chat-scoped memory store
- [ ] Built-in memory tools (read / write / list) as MCP tools
- [ ] History store exposed as MCP tools
- [ ] Storage operations unified through tool interface

## Phase 3 — Goals & Tracing
- [ ] Goal / todo system (simple list with status)
- [ ] Built-in goal tools (create / update / list)
- [ ] Trace logger: configurable verbosity, .md output
- [ ] Subagent tracing with proper indentation

## Phase 4 — Subagents & User Input
- [ ] Subagent runner: spawn child agent, collect final document, return to parent
- [ ] Built-in `ask_user` tool backed by developer-provided async callback
- [ ] Per-tool approval flag (`requires_approval=True`)

## Phase 5 — Context Management
- [ ] Context window tracking (token counting)
- [ ] Summarization strategy for old messages

## Phase 6 — Documentation & Release
- [ ] API reference docs
- [ ] Tutorial / quickstart guide
- [ ] PyPI publish workflow
- [ ] End-to-end integration tests
