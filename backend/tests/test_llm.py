import os

# Set a dummy API key before importing anything that reads settings
os.environ.setdefault("LLM_API_KEY", "sk-test-dummy-key")

from app.llm.client import get_llm
from app.llm.embeddings import get_embeddings


def test_llm_initialization():
    llm = get_llm()
    assert llm is not None


def test_embeddings_initialization():
    emb = get_embeddings()
    assert emb is not None
