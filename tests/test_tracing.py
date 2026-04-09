"""Tests for Tracer (Phase 3 — stubs)."""

from __future__ import annotations

import pytest


class TestTracer:
    @pytest.mark.skip(reason="Phase 3 — not yet implemented")
    def test_log_message_writes_to_file(self) -> None:
        ...

    @pytest.mark.skip(reason="Phase 3 — not yet implemented")
    def test_trace_level_minimal_skips_messages(self) -> None:
        ...

    @pytest.mark.skip(reason="Phase 3 — not yet implemented")
    def test_trace_level_verbose_includes_everything(self) -> None:
        ...

    @pytest.mark.skip(reason="Phase 3 — not yet implemented")
    def test_subagent_tracer_increases_depth(self) -> None:
        ...
