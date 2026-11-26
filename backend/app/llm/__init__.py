"""app/llm/__init__.py — LLM runtime package exports."""
from .ollama_client import OllamaClient
from .router import LocalModelRouter, global_local_router

__all__ = ["OllamaClient", "LocalModelRouter", "global_local_router"]
