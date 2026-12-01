"""Health check: is Ollama running, and do the LLM and embedding model respond?

Run it with:  uv run python -m app.health
"""

import sys
from dataclasses import dataclass, field

import httpx

from app.config import Settings, get_settings


@dataclass
class HealthReport:
    """Result of one health check."""

    ollama_up: bool = False
    llm_ok: bool = False
    embed_ok: bool = False
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """True only when Ollama, the LLM and the embedding model all work."""
        return self.ollama_up and self.llm_ok and self.embed_ok


def check_llm(client: httpx.Client, model: str) -> bool:
    """Ask the LLM for a very short answer; True if it returns any text."""
    resp = client.post(
        "/api/generate",
        json={
            "model": model,
            "prompt": "Reply with OK.",
            "stream": False,
            "options": {"num_predict": 5},
        },
    )
    resp.raise_for_status()
    return bool(resp.json().get("response", "").strip())


def check_embedding(client: httpx.Client, model: str) -> bool:
    """Embed one word; True if a non-empty vector comes back."""
    resp = client.post("/api/embed", json={"model": model, "input": "wafer"})
    resp.raise_for_status()
    vectors = resp.json().get("embeddings", [])
    return bool(vectors) and len(vectors[0]) > 0


def ollama_error(resp: httpx.Response) -> str:
    """Return Ollama's own error message (it sends {"error": "..."}), or the status line."""
    try:
        message = resp.json().get("error")
    except ValueError:
        message = None
    return f"HTTP {resp.status_code}: {message or resp.reason_phrase}"


def run_health_check(settings: Settings, client: httpx.Client | None = None) -> HealthReport:
    """Check Ollama, then the LLM, then the embedding model.

    A client can be passed in so tests can use a fake Ollama.
    """
    report = HealthReport()
    own_client = client is None
    client = client or httpx.Client(base_url=settings.ollama_url, timeout=settings.request_timeout)
    try:
        try:
            client.get("/api/version").raise_for_status()
            report.ollama_up = True
        except httpx.HTTPError as exc:
            report.errors.append(f"Ollama not reachable at {settings.ollama_url}: {exc}")
            return report
        for name, check, model in (
            ("llm", check_llm, settings.llm_model),
            ("embed", check_embedding, settings.embed_model),
        ):
            try:
                setattr(report, f"{name}_ok", check(client, model))
            except httpx.HTTPStatusError as exc:
                report.errors.append(f"Model '{model}' failed: {ollama_error(exc.response)}")
            except httpx.HTTPError as exc:
                report.errors.append(f"Model '{model}' failed: {exc}")
        return report
    finally:
        if own_client:
            client.close()


def main() -> int:
    """Print the health report; exit code 0 if healthy, 1 if not."""
    settings = get_settings()
    report = run_health_check(settings)
    print(f"Ollama ({settings.ollama_url}): {'OK' if report.ollama_up else 'FAIL'}")
    print(f"LLM ({settings.llm_model}): {'OK' if report.llm_ok else 'FAIL'}")
    print(f"Embeddings ({settings.embed_model}): {'OK' if report.embed_ok else 'FAIL'}")
    for err in report.errors:
        print(f"  - {err}")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
