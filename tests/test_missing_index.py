"""Test that search() fails fast when index is missing, without calling embed_question().

This directly tests the fail-fast contract: open_collection() is called before embed_question(),
so a missing index raises FileNotFoundError immediately without making an API call.
"""

import pytest
from unittest.mock import Mock

import handbook_search


def test_search_fails_fast_without_index_or_embedding(monkeypatch):
    """Verify search() propagates FileNotFoundError and doesn't call embed_question()."""

    # Mock open_collection to raise FileNotFoundError
    def mock_open_collection():
        raise FileNotFoundError("The handbook index is missing. Please run: uv run build_index.py")

    monkeypatch.setattr(handbook_search, "open_collection", mock_open_collection)

    # Mock embed_question to fail if called
    mock_embed = Mock(side_effect=Exception("embed_question should not be called"))
    monkeypatch.setattr(handbook_search, "embed_question", mock_embed)

    # Verify that search raises FileNotFoundError
    with pytest.raises(FileNotFoundError, match="The handbook index is missing"):
        handbook_search.search("test question")

    # Verify that embed_question was never called (no API call made)
    mock_embed.assert_not_called()
