"""Embedders: turn text into vectors. Tests use a fake one."""

from typing import Protocol

import httpx

from app.config import Settings


class Embedder(Protocol):
    """Anything with an embed() method can be used by the ingester."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one vector per input text."""
        ...


class OllamaEmbedder:
    """Embeds text with the embedding model served by Ollama (/api/embed)."""

    def __init__(
        self, settings: Settings, client: httpx.Client | None = None, batch_size: int = 32
    ):
        self.model = settings.embed_model
        self.batch_size = batch_size
        self.client = client or httpx.Client(
            base_url=settings.ollama_url, timeout=settings.request_timeout
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed in batches, so long documents do not make one huge request."""
        vectors: list[list[float]] = []
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start : start + self.batch_size]
            resp = self.client.post("/api/embed", json={"model": self.model, "input": batch})
            resp.raise_for_status()
            vectors.extend(resp.json()["embeddings"])
        return vectors
