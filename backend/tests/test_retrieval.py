import math
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
from app.memory.retrieval import MemoryRetriever


def _make_retriever():
    """Create a MemoryRetriever with the MemoryStore mocked out."""
    with patch("app.memory.retrieval.MemoryStore"):
        return MemoryRetriever("test")


def test_recency_decay():
    r = _make_retriever()
    now = datetime.now().timestamp()
    # Recent memory (1 hour ago) should have higher recency
    recent = r._compute_recency(now - 3600, now)
    old = r._compute_recency(now - 86400, now)
    assert recent > old
    assert recent > 0.9
    assert old < 0.5


def test_score_computation():
    r = _make_retriever()
    now = datetime.now().timestamp()
    memory = {
        "timestamp": now - 3600,
        "importance": 8.0,
        "score": 0.9,
    }
    score = r._compute_score(memory, now)
    assert 0 <= score <= 1
