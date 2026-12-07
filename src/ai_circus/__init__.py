"""AI Circus: A building block for generative AI tool applications.

This package provides state-of-the-art tools and components for building intelligent
AI applications with LangChain, LangGraph, and various LLM providers.

Main components:
- assistants: Pre-built AI assistant workflows
- core: Core utilities (logger, system info, models)
- tools: Command-line tools and utilities
- models: LLM and embedding model initialization
"""

from __future__ import annotations

from importlib.metadata import version

from ai_circus.assistants.document_extractor import DocumentExtractor
from ai_circus.assistants.retriever import Retriever
from ai_circus.core.logger import get_logger
from ai_circus.data_model import get_env_config
from ai_circus.models import get_embeddings, get_llm

# Read from the installed package metadata (pyproject.toml), so it never drifts from the release version.
__version__ = version("ai-circus")
__author__ = "Angel Martinez-Tenor"
__all__: list[str] = [
    "DocumentExtractor",
    "Retriever",
    "get_embeddings",
    "get_env_config",
    "get_llm",
    "get_logger",
]
