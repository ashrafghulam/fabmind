"""Ingestion tests with a fake embedder (no Ollama needed)."""

import hashlib
import shutil
from pathlib import Path

import chromadb
import pytest

from app.config import Settings
from app.rag.ingest import ingest
from app.rag.splitter import detect_lang

FIXTURES = Path(__file__).parent / "fixtures"


class FakeEmbedder:
    """Deterministic 8-number vectors from a hash of the text."""

    def __init__(self) -> None:
        self.calls = 0

    def embed(self, texts: list[str]) -> list[list[float]]:
        self.calls += 1
        return [[b / 255 for b in hashlib.sha256(t.encode()).digest()[:8]] for t in texts]


@pytest.fixture
def setup(tmp_path: Path) -> tuple[Settings, Path, object]:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "edge_ring.md").write_text(
        "# Edge ring\n\n" + "Edge-ring defects appear near the wafer edge. " * 60
    )
    (docs / "中文.md").write_text("晶圓邊緣環狀缺陷常與蝕刻製程有關。" * 40)
    shutil.copy(FIXTURES / "sample.pdf", docs / "sample.pdf")
    (docs / "README.md").write_text("This folder holds the documents.")  # must be ignored
    settings = Settings(
        docs_dir=str(docs), chroma_dir=str(tmp_path / "chroma"), chunk_size=300, chunk_overlap=50
    )
    collection = chromadb.EphemeralClient().create_collection(f"t{tmp_path.name[-8:]}")
    return settings, docs, collection


def test_first_run_ingests_all_files_with_metadata(setup: tuple) -> None:
    settings, _, col = setup
    report = ingest(settings, FakeEmbedder(), col)
    assert sorted(report.added) == ["edge_ring.md", "sample.pdf", "中文.md"]
    metas = col.get(include=["metadatas"])["metadatas"]
    pdf_pages = {m["page"] for m in metas if m["source"] == "sample.pdf"}
    assert pdf_pages == {1, 2}  # page numbers kept from the PDF
    assert {m["lang"] for m in metas if m["source"] == "中文.md"} == {"zh"}
    assert all(m["lang"] == "en" for m in metas if m["source"] == "edge_ring.md")


def test_second_run_skips_unchanged_files(setup: tuple) -> None:
    settings, _, col = setup
    ingest(settings, FakeEmbedder(), col)
    count = col.count()
    embedder = FakeEmbedder()
    report = ingest(settings, embedder, col)
    assert sorted(report.skipped) == ["edge_ring.md", "sample.pdf", "中文.md"]
    assert embedder.calls == 0 and col.count() == count


def test_changed_file_is_reingested_and_old_chunks_replaced(setup: tuple) -> None:
    settings, docs, col = setup
    ingest(settings, FakeEmbedder(), col)
    (docs / "edge_ring.md").write_text("Short new text about scratches.")
    report = ingest(settings, FakeEmbedder(), col)
    assert report.updated == ["edge_ring.md"]
    texts = col.get(where={"source": "edge_ring.md"})["documents"]
    assert texts == ["Short new text about scratches."]


def test_deleted_file_is_removed_from_index(setup: tuple) -> None:
    settings, docs, col = setup
    ingest(settings, FakeEmbedder(), col)
    (docs / "sample.pdf").unlink()
    report = ingest(settings, FakeEmbedder(), col)
    assert report.removed == ["sample.pdf"]
    assert col.get(where={"source": "sample.pdf"})["ids"] == []


def test_missing_folder_gives_empty_report(tmp_path: Path) -> None:
    settings = Settings(docs_dir=str(tmp_path / "nope"))
    col = chromadb.EphemeralClient().create_collection(f"e{tmp_path.name[-8:]}")
    report = ingest(settings, FakeEmbedder(), col)
    assert report.added == [] and col.count() == 0


@pytest.mark.parametrize(
    ("text", "lang"), [("Edge ring defect", "en"), ("邊緣環狀缺陷", "zh"), ("123 !!", "en")]
)
def test_detect_lang(text: str, lang: str) -> None:
    assert detect_lang(text) == lang
