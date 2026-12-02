"""Split pages into overlapping chunks and tag each chunk's language."""

from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.loader import Page

# Chinese sentence endings are added so Chinese text also splits at sentences.
SEPARATORS = ["\n\n", "\n", "。", "！", "？", ". ", " ", ""]


@dataclass(frozen=True)
class Chunk:
    """A piece of text ready to embed, with where it came from."""

    text: str
    source: str
    page: int
    lang: str


def detect_lang(text: str) -> str:
    """'zh' if at least 20% of letters are CJK characters, else 'en'."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return "en"
    cjk = sum(1 for c in letters if "一" <= c <= "鿿")
    return "zh" if cjk / len(letters) >= 0.2 else "en"


def split_pages(pages: list[Page], chunk_size: int, chunk_overlap: int) -> list[Chunk]:
    """Split every page separately, so each chunk keeps one page number."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap, separators=SEPARATORS
    )
    chunks: list[Chunk] = []
    for page in pages:
        for piece in splitter.split_text(page.text):
            chunks.append(Chunk(piece, page.source, page.page, detect_lang(piece)))
    return chunks
