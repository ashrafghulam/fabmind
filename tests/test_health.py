"""Health check tests with a fake Ollama (no real model needed)."""

import httpx
import pytest

from app.config import Settings
from app.health import run_health_check

SETTINGS = Settings(ollama_url="http://fake-ollama", llm_model="llm-x", embed_model="emb-y")


def make_client(handler: httpx.MockTransport) -> httpx.Client:
    """Build an httpx client that talks to the fake transport."""
    return httpx.Client(base_url=SETTINGS.ollama_url, transport=handler)


def healthy(request: httpx.Request) -> httpx.Response:
    """Fake Ollama where everything works."""
    if request.url.path == "/api/version":
        return httpx.Response(200, json={"version": "0.0.0"})
    if request.url.path == "/api/generate":
        return httpx.Response(200, json={"response": "OK"})
    if request.url.path == "/api/embed":
        return httpx.Response(200, json={"embeddings": [[0.1, 0.2, 0.3]]})
    return httpx.Response(404)


def test_all_ok() -> None:
    """Ollama up, LLM answers, embedding returns a vector -> healthy."""
    report = run_health_check(SETTINGS, make_client(httpx.MockTransport(healthy)))
    assert report.ok
    assert report.errors == []


def test_ollama_down() -> None:
    """Connection error -> not healthy, with a clear error message."""

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    report = run_health_check(SETTINGS, make_client(httpx.MockTransport(down)))
    assert not report.ok
    assert not report.ollama_up
    assert "not reachable" in report.errors[0]


def test_missing_embedding_model() -> None:
    """Embedding model not pulled (Ollama answers 404) -> LLM ok, embed fails."""

    def no_embed(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/embed":
            return httpx.Response(404, json={"error": "model not found"})
        return healthy(request)

    report = run_health_check(SETTINGS, make_client(httpx.MockTransport(no_embed)))
    assert report.llm_ok
    assert not report.embed_ok
    assert "emb-y" in report.errors[0]
    assert "model not found" in report.errors[0]


def test_settings_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Env vars override the defaults (no hard-coded model names)."""
    monkeypatch.setenv("LLM_MODEL", "llama3.2:3b")
    assert Settings().llm_model == "llama3.2:3b"
