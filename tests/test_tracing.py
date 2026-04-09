"""Tests for Tracer."""

from __future__ import annotations


class TestTracer:
    def test_log_message_writes_to_file(self, tmp_data_dir) -> None:
        """Logging a message appends to the trace file."""
        ...

    def test_trace_level_minimal_skips_messages(self, tmp_data_dir) -> None:
        """MINIMAL level only logs errors and start/end."""
        ...

    def test_trace_level_verbose_includes_everything(self, tmp_data_dir) -> None:
        """VERBOSE level logs token counts, timing, full payloads."""
        ...

    def test_subagent_tracer_increases_depth(self, tmp_data_dir) -> None:
        """subagent_tracer() returns a tracer with depth + 1."""
        ...
