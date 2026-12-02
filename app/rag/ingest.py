"""Ingest documents into a persistent Chroma collection.

Re-running is cheap: files whose SHA-256 has not changed are skipped,
changed files are re-ingested, and files removed from the folder are
removed from the index.

Run it with:  uv run python -m app.rag.ingest
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import chromadb

from app.config import Settings, get_settings
from app.rag.embedder import Embedder, OllamaEmbedder
from app.rag.loader import file_hash, list_documents, load_pages
from app.rag.splitter import split_pages


@dataclass
class IngestReport:
    """What one ingestion run did."""

    added: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    empty: list[str] = field(default_factory=list)
    chunks_added: int = 0


def get_collection(settings: Settings) -> Any:
    """Open (or create) the persistent Chroma collection."""
    client = chromadb.PersistentClient(path=settings.chroma_dir)
    return client.get_or_create_collection(
        name=settings.collection_name, metadata={"hnsw:space": "cosine"}
    )


def stored_hashes(collection: Any) -> dict[str, str]:
    """Map of source file name -> file hash for everything already indexed."""
    data = collection.get(include=["metadatas"])
    return {m["source"]: m["file_hash"] for m in (data["metadatas"] or [])}


def ingest_file(
    path: Path, digest: str, collection: Any, embedder: Embedder, settings: Settings
) -> int:
    """Load, split, embed and store one file. Returns the number of chunks."""
    chunks = split_pages(load_pages(path), settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        return 0
    vectors = embedder.embed([c.text for c in chunks])
    collection.add(
        ids=[f"{digest[:16]}-{i}" for i in range(len(chunks))],
        documents=[c.text for c in chunks],
        embeddings=vectors,
        metadatas=[
            {"source": c.source, "page": c.page, "lang": c.lang, "file_hash": digest, "chunk": i}
            for i, c in enumerate(chunks)
        ],
    )
    return len(chunks)


def ingest(settings: Settings, embedder: Embedder, collection: Any | None = None) -> IngestReport:
    """Bring the collection in line with the files in settings.docs_dir."""
    collection = collection if collection is not None else get_collection(settings)
    report = IngestReport()
    known = stored_hashes(collection)
    files = list_documents(Path(settings.docs_dir))

    for path in files:
        digest = file_hash(path)
        old = known.get(path.name)
        if old == digest:
            report.skipped.append(path.name)
            continue
        if old is not None:
            collection.delete(where={"source": path.name})
        n = ingest_file(path, digest, collection, embedder, settings)
        if n == 0:
            report.empty.append(path.name)
            continue
        (report.updated if old is not None else report.added).append(path.name)
        report.chunks_added += n

    present = {p.name for p in files}
    for source in sorted(set(known) - present):
        collection.delete(where={"source": source})
        report.removed.append(source)
    return report


def main() -> None:
    """Ingest the configured folder with the Ollama embedder and print a summary."""
    settings = get_settings()
    report = ingest(settings, OllamaEmbedder(settings))
    total = get_collection(settings).count()
    print(
        f"Added {len(report.added)}, updated {len(report.updated)}, skipped {len(report.skipped)}, "
        f"removed {len(report.removed)}, empty {len(report.empty)} files; "
        f"{report.chunks_added} new chunks; {total} chunks in '{settings.collection_name}'."
    )
    for name in report.empty:
        print(f"  - no text found in {name} (scanned PDF?)")


if __name__ == "__main__":
    main()
