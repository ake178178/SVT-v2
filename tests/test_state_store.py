"""Tests for state store."""

import tempfile
from pathlib import Path

import pytest

from svt_assistant.state_store import StateStore


def test_state_store():
    """Test state store operations."""
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "test_state.json"
        store = StateStore(state_file)
        
        # Initially not processed
        assert not store.is_processed("2024-11-02")
        
        # Mark as processed
        store.mark_processed("2024-11-02")
        assert store.is_processed("2024-11-02")
        
        # Check processed dates
        dates = store.get_processed_dates()
        assert "2024-11-02" in dates
        
        # Another date not processed
        assert not store.is_processed("2024-11-03")


