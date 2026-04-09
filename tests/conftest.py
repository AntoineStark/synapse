"""Shared test fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

TEST_MODEL = "openai/test-model"


@pytest.fixture
def tmp_data_dir(tmp_path: Path) -> Path:
    """Provide a temporary data directory for tests."""
    data_dir = tmp_path / "synapse-test-data"
    data_dir.mkdir()
    return data_dir
