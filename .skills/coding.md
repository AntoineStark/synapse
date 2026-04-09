---
description: Coding standards for the synapse project
---

# Coding Standards

## File Organization
- **One file = one idea.** Each module should have a single, clear responsibility.
- **One function = one action.** Functions should do one thing and be easy to name.
- Keep files short. If a file grows past ~150 lines, consider splitting it.

## Code Style
- Python 3.10+. Use `from __future__ import annotations` where needed.
- Type hints on all public function signatures.
- Use `dataclass` or `NamedTuple` for structured data — avoid raw dicts.
- Prefer composition over inheritance.
- No god classes. The `Agent` class delegates to focused collaborators.

## Naming
- Modules: `snake_case.py`
- Classes: `PascalCase`
- Functions/methods: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Private: prefix with `_`

## Error Handling
- Validate at system boundaries (user input, file I/O, network).
- Don't add try/except for things that can't fail.
- Use custom exception classes in `synapse.errors` when the caller needs to distinguish error types.

## Testing
- Every public function/method gets a test.
- Tests live in `tests/` mirroring `src/synapse/` structure.
- Use `pytest` with `pytest-asyncio` for async tests.
- Test names: `test_<what>_<condition>_<expected>` (e.g., `test_chat_no_tools_returns_text`).
- Mock external services (LiteLLM calls). Never hit real APIs in unit tests.

## Dependencies
- Keep dependencies minimal.
- `litellm` for model calls, `python-ulid` for IDs. That's it for core.
- Dev dependencies: `pytest`, `pytest-asyncio`, `pytest-cov`, `ruff`, `mypy`.

## Async
- Public API is async-first.
- Internal helpers can be sync when they don't do I/O.
- Use `asyncio.to_thread()` for blocking file I/O if needed.
