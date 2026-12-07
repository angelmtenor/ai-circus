"""
Retriever module for indexing and querying documents using FAISS.
Author: Angel Martinez-Tenor, 2026.
"""

from __future__ import annotations

from typing import Any, Literal

import faiss
import numpy as np
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.retrievers import BaseRetriever
from pydantic import PrivateAttr

from ai_circus.core.logger import get_logger
from ai_circus.models import get_embeddings

logger = get_logger(__name__)


class FaissStore:
    """A minimal in-memory vector store: an exact (flat L2) FAISS index plus the documents it points to."""

    def __init__(self, embeddings: Embeddings) -> None:
        """
        Create an empty store. The index is built on the first add, once the embedding dimension is known.

        Args:
            embeddings (Embeddings): Embeddings used for both documents and queries.
        """
        self._embeddings = embeddings
        self._index: faiss.IndexFlatL2 | None = None
        self.documents: list[Document] = []

    def add_documents(self, documents: list[Document]) -> None:
        """
        Embed the documents and add them to the index.

        Args:
            documents (list[Document]): Documents to add.
        """
        if not documents:
            return
        vectors = np.asarray(self._embeddings.embed_documents([d.page_content for d in documents]), dtype=np.float32)
        if self._index is None:
            self._index = faiss.IndexFlatL2(vectors.shape[1])
        self._index.add(vectors)
        self.documents.extend(documents)

    def similarity_search(self, query: str, k: int) -> list[Document]:
        """
        Return the k documents closest to the query (nearest first).

        Args:
            query (str): The query string.
            k (int): Number of documents to return.

        Returns:
            list[Document]: Up to k documents.
        """
        if self._index is None or k <= 0:
            return []
        vector = np.asarray([self._embeddings.embed_query(query)], dtype=np.float32)
        _, indices = self._index.search(vector, min(k, len(self.documents)))
        return [self.documents[i] for i in indices[0] if i != -1]


class Retriever(BaseRetriever):
    """Retriever class for indexing and querying documents using FAISS, with optional hybrid BM25 retrieval."""

    _embeddings: Embeddings = PrivateAttr()
    _hybrid: bool = PrivateAttr()
    _default_k: int = PrivateAttr()
    _vectorstore: FaissStore = PrivateAttr()
    _documents: list[Document] = PrivateAttr(default_factory=list)

    @property
    def embeddings(self) -> Embeddings:
        """The embeddings instance."""
        return self._embeddings

    @property
    def hybrid(self) -> bool:
        """Whether hybrid retrieval is enabled."""
        return self._hybrid

    @property
    def default_k(self) -> int:
        """The default number of documents to retrieve."""
        return self._default_k

    @property
    def vectorstore(self) -> FaissStore:
        """The FAISS vector store."""
        return self._vectorstore

    @property
    def documents(self) -> list[Document]:
        """The list of documents for hybrid retrieval."""
        return self._documents

    def __init__(
        self,
        embeddings: Embeddings | None = None,
        model_choice: Literal["openai", "google"] | None = None,
        hybrid: bool = False,
        default_k: int = 4,
        **kwargs: Any,
    ) -> None:
        """
        Initialize the retriever with embeddings and FAISS vector store.

        Args:
            embeddings (Embeddings, optional): Embeddings object to use. If None, created based on model_choice.
            model_choice (Literal["openai", "google"], optional): Model for embeddings if embeddings is None.
                Defaults to the configured LLM_PROVIDER.
            hybrid (bool, optional): Whether to use hybrid retrieval with BM25. Defaults to False.
            default_k (int, optional): Default number of documents to retrieve. Defaults to 4.
            **kwargs: Additional keyword arguments passed to BaseRetriever.
        """
        super().__init__(**kwargs)
        if embeddings is None:
            self._embeddings = get_embeddings(model_choice)
        else:
            self._embeddings = embeddings

        self._hybrid = hybrid
        self._default_k = default_k

        self._vectorstore = FaissStore(self._embeddings)

        if hybrid:
            self._documents = []

        resolved_model = type(self._embeddings).__name__ if embeddings is None else "custom"
        logger.info(f"Retriever initialized with model: {resolved_model}, vector_db: faiss, hybrid: {hybrid}")

    def add_texts(self, texts: list[str], metadatas: list[dict] | None = None) -> None:
        """
        Add a list of texts to the FAISS vector store and, if hybrid, to the documents list.

        Args:
            texts (list[str]): List of text documents to add.
            metadatas (list[dict], optional): List of metadata dictionaries for each text.
        """
        if not texts:
            logger.warning("No texts provided to add_texts")
            return

        if metadatas is None:
            metadatas = [{}] * len(texts)
        if len(texts) != len(metadatas):
            raise ValueError(f"Length of texts ({len(texts)}) must match metadatas ({len(metadatas)})")

        documents = [Document(page_content=text, metadata=meta) for text, meta in zip(texts, metadatas, strict=True)]
        self.vectorstore.add_documents(documents)
        if self.hybrid:
            self.documents.extend(documents)
        logger.info(f"Added {len(texts)} texts to the FAISS vector store")

    def retrieve(self, query: str, k: int | None = None) -> list[Document]:
        """
        Retrieve the top k relevant documents for the given query.

        Args:
            query (str): The query string.
            k (int, optional): Number of documents to retrieve. Defaults to the instance's default_k.

        Returns:
            list[Document]: List of relevant documents.
        """
        if not query.strip():
            logger.warning("Empty query provided")
            return []

        if self.hybrid:
            # NOTE: True BM25 hybrid retrieval is not yet implemented.
            # Falls back to vector-only search. Implement BM25 fusion here when needed.
            logger.warning("hybrid=True is set but BM25 is not yet implemented — using vector search only")

        k = k if k is not None else self.default_k
        return self.vectorstore.similarity_search(query, k)

    def _get_relevant_documents(self, query: str, *, run_manager: object | None = None) -> list[Document]:
        """
        Implement abstract retrieval method required by BaseRetriever.

        Args:
            query (str): The query string.
            run_manager (object, optional): Run manager for tracking. Defaults to None.

        Returns:
            list[Document]: List of relevant documents.
        """
        return self.retrieve(query)


if __name__ == "__main__":
    # Example usage for testing
    sample_texts = [
        "Python is a versatile programming language.",
        "Java is used for enterprise applications.",
    ]

    # Test with FAISS
    retriever_faiss = Retriever()
    retriever_faiss.add_texts(sample_texts)
    query = "programming language"
    results = retriever_faiss.retrieve(query)
    for i, doc in enumerate(results):
        logger.info(f"FAISS Result {i + 1}: {doc.page_content[:100]}...")

    # Test with hybrid retrieval (using FAISS)
    retriever_hybrid = Retriever(hybrid=True)
    retriever_hybrid.add_texts(sample_texts)
    results = retriever_hybrid.retrieve(query)
    for i, doc in enumerate(results):
        logger.info(f"Hybrid Result {i + 1}: {doc.page_content[:100]}...")
