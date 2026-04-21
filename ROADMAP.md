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

## Phase 2 — Memory & History Tools ✅
- [x] Project-scoped memory store (one .md file per memory in `{root_dir}/memories/`)
- [x] `main.md` memory always injected into system prompt
- [x] Memory file list injected into prompt (agent knows what exists)
- [x] Separate memory tools: `read_memory`, `write_memory`, `list_memories`, `delete_memory`
- [x] Write = append with timestamps (create if new)
- [x] Read-only history tools: `list_chats`, `load_chat`
- [x] Built-in tools auto-registered; `builtin_tools` param to control
- [x] Duplicate tool call detection in agent loop
- [x] `message_to_dict` always includes `content` key
- [x] Stronger memory guidance (broad categories, main memory)
- [x] Tests for memory store, memory tools, history tools, dedup

## Phase 3 — Goals, Tracing & Agentic Prompt ✅
- [x] GoalStore: per-chat goals persisted to `chats/{id}/goals.json`
- [x] Built-in goal tools: `create_goals`, `update_goal`, `list_goals`
- [x] `create_goals` accepts titles list + optional completed list, replaces all
- [x] Auto-numbered goal IDs (1, 2, 3...)
- [x] Tracer: always-on, human-readable .md trace at `chats/{id}/trace.md`
- [x] Trace levels: MINIMAL (errors only), CONVERSATION (default), VERBOSE (no truncation)
- [x] Tracer logs: system prompt (once), user/assistant messages, tool calls/results
- [x] Subagent tracer with indented output in same file
- [x] Tracer wired into AgentLoop (both run and stream)
- [x] Unified agentic base prompt (replaced 3 separate skill files)
- [x] System prompt built once per Agent session, not rebuilt every turn
- [x] 125 tests passing, 4 skipped (subagent stubs)

## Phase 4 — Subagents & User Input ✅
- [x] SubagentRunner: spawns child AgentLoop with parent context + filtered tools
- [x] `run_subagent` tool: builtin tool that delegates to internal SubagentRunner
- [x] `ask_user` tool: raises InputRequired, loop yields INPUT_REQUEST chunk
- [x] Stream-driven input: consumer calls `chunk.input_request.respond(answer)` to resume
- [x] ask_user disabled in non-streaming mode (error ToolResult)
- [x] ToolApprovalDenied caught in loop, converted to error ToolResult (not crash)
- [x] ToolRegistry.filter() for subagent tool filtering
- [x] Removed input_handler from Agent.__init__ (stream handles it via chunks)
- [x] Subagent factory wired into ToolContext.metadata per-turn
- [x] Builtin groups: `user_input` (ask_user), `subagent` (run_subagent)
- [x] 147 tests passing

## Phase 5 — Context Management
- [ ] Context window tracking (token counting)
- [ ] Summarization strategy for old messages

## Phase 6 — Documentation & Release
- [ ] API reference docs
- [ ] Tutorial / quickstart guide
- [ ] PyPI publish workflow
- [ ] End-to-end integration tests
