---
description: Git workflow — always test before committing
---

# Git Workflow

## Commit Rules
1. **Run tests before every commit.** No exceptions.
   ```bash
   uv run pytest
   ```
2. **Run linting before every commit.**
   ```bash
   uv run ruff check src/ tests/
   ```
3. Only commit when both pass with zero errors.

## Commit Messages
- Use conventional commits: `type: short description`
- Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`
- Keep the subject line under 72 characters.
- Examples:
  - `feat: add @tool decorator and registry`
  - `test: add unit tests for memory store`
  - `fix: handle missing chat history file`

## Branching
- `main` is always in a passing state.
- Feature work can happen on `main` for now (single developer).
- Create branches for experimental or risky changes.

## Workflow
1. Write or update tests for the feature.
2. Implement the feature.
3. Run `uv run pytest` — fix until green.
4. Run `uv run ruff check src/ tests/` — fix until clean.
5. `git add` the relevant files.
6. `git commit -m "type: description"`
