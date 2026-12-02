"""Load PDF and Markdown files into page-level text records."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

SUPPORTED = {".pdf", ".md", ".markdown", ".txt"}


@dataclass(frozen=True)
class Page:
    """Text of one page of one file. Markdown/text files count as page 1."""

    source: str
    page: int
    text: str


def file_hash(path: Path) -> str:
    """SHA-256 of a file's bytes; used to skip files that did not change."""
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def list_documents(docs_dir: Path) -> list[Path]:
    """All supported files in the folder (not recursive), sorted by name.

    README files are skipped: they describe the folder, they are not documents.
    """
    if not docs_dir.exists():
        return []
    return sorted(
        p
        for p in docs_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED and not p.stem.upper().startswith("README")
    )


def load_pages(path: Path) -> list[Page]:
    """Read a file into pages; empty pages are dropped."""
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(path)
        pages = [
            Page(path.name, i + 1, (pg.extract_text() or "").strip())
            for i, pg in enumerate(reader.pages)
        ]
    else:
        pages = [Page(path.name, 1, path.read_text(encoding="utf-8", errors="ignore").strip())]
    return [p for p in pages if p.text]
