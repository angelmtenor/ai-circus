"""Tests for the FAISS-backed Retriever.

Author: Angel Martinez-Tenor, 2026.
"""

from __future__ import annotations

import pytest
from langchain_core.embeddings import Embeddings

from ai_circus.assistants.retriever import FaissStore, Retriever


class KeywordEmbeddings(Embeddings):
    """Deterministic, offline embeddings: one dimension per keyword, 1.0 when the text contains it."""

    KEYWORDS = ("python", "java", "rust")

    def __init__(self) -> None:
        """Start with no recorded calls."""
        self.calls = 0

    def _embed(self, text: str) -> list[float]:
        return [1.0 if word in text.lower() else 0.0 for word in self.KEYWORDS]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed each text and count the call."""
        self.calls += 1
        return [self._embed(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        """Embed the query and count the call."""
        self.calls += 1
        return self._embed(text)


TEXTS = ["Python is a versatile language.", "Java runs the enterprise.", "Rust is memory safe."]


def make_retriever(**kwargs: object) -> Retriever:
    """Build a Retriever over the offline keyword embeddings."""
    return Retriever(embeddings=KeywordEmbeddings(), **kwargs)


def test_init_does_not_call_the_embeddings() -> None:
    """Building an empty retriever must not spend an embeddings call (no placeholder document)."""
    retriever = make_retriever()

    assert retriever.embeddings.calls == 0
    assert retriever.vectorstore.documents == []


def test_add_texts_requires_matching_metadata_length() -> None:
    """add_texts should reject mismatched texts/metadatas lengths."""
    retriever = make_retriever()

    with pytest.raises(ValueError, match="must match"):
        retriever.add_texts(["a", "b"], metadatas=[{"source": "x"}])


def test_add_texts_populates_vectorstore_and_hybrid_documents() -> None:
    """add_texts should add documents to the vectorstore, and to .documents when hybrid=True."""
    retriever = make_retriever(hybrid=True)

    retriever.add_texts(["a", "b"], metadatas=[{"source": "x"}, {"source": "y"}])

    assert [d.page_content for d in retriever.vectorstore.documents] == ["a", "b"]
    assert [d.metadata["source"] for d in retriever.documents] == ["x", "y"]


def test_retrieve_returns_empty_list_for_blank_query() -> None:
    """retrieve() should short-circuit on empty/whitespace-only queries."""
    retriever = make_retriever()

    assert retriever.retrieve("   ") == []


def test_retrieve_on_empty_store_returns_empty_list() -> None:
    """Querying before anything is indexed returns nothing instead of failing."""
    assert make_retriever().retrieve("python") == []


def test_retrieve_returns_nearest_documents_first() -> None:
    """retrieve() returns the closest document first and honours default_k."""
    retriever = make_retriever(default_k=1)
    retriever.add_texts(TEXTS)

    assert [d.page_content for d in retriever.retrieve("tell me about rust")] == [TEXTS[2]]
    assert retriever.retrieve("java", k=2)[0].page_content == TEXTS[1]


def test_retrieve_caps_k_at_the_number_of_documents() -> None:
    """Asking for more documents than indexed returns all of them, without FAISS's -1 padding."""
    retriever = make_retriever()
    retriever.add_texts(TEXTS[:2])

    assert len(retriever.retrieve("python", k=10)) == 2


def test_store_adds_across_several_calls() -> None:
    """Later adds extend the same index; ids stay aligned with the documents."""
    store = FaissStore(KeywordEmbeddings())
    store.add_documents([])
    assert store.similarity_search("rust", k=1) == []

    retriever = make_retriever()
    retriever.add_texts(TEXTS[:1])
    retriever.add_texts(TEXTS[1:])

    assert retriever.retrieve("rust", k=1)[0].page_content == TEXTS[2]


def test_get_relevant_documents_delegates_to_retrieve() -> None:
    """The BaseRetriever hook should delegate to retrieve()."""
    retriever = make_retriever()
    retriever.add_texts(["only python text"])

    docs = retriever._get_relevant_documents("python")

    assert [d.page_content for d in docs] == ["only python text"]
