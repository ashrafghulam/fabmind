"""Download open-access demo papers from arXiv into data/docs/.

The PDFs stay on your machine (data/docs/ is git-ignored): the papers belong
to their authors. A SOURCES.csv file records title, arXiv id and link for each.

Usage:  uv run python scripts/download_papers.py [--max 25] [--query "..."]
"""

import argparse
import csv
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import httpx

API = "https://export.arxiv.org/api/query"
ATOM = "{http://www.w3.org/2005/Atom}"
DEFAULT_QUERIES = [
    'all:"wafer map"',
    'all:"wafer defect"',
    'abs:semiconductor AND abs:"defect inspection"',
    'abs:semiconductor AND abs:yield AND abs:"machine learning"',
]


@dataclass(frozen=True)
class Paper:
    """One arXiv search result."""

    arxiv_id: str
    title: str
    pdf_url: str


def parse_feed(xml_text: str) -> list[Paper]:
    """Read papers from an arXiv Atom feed."""
    root = ET.fromstring(xml_text)
    papers = []
    for entry in root.findall(f"{ATOM}entry"):
        raw_id = (entry.findtext(f"{ATOM}id") or "").rsplit("/abs/", 1)[-1]
        arxiv_id = raw_id.split("v")[0] if raw_id[:4].isdigit() else raw_id
        title = " ".join((entry.findtext(f"{ATOM}title") or "").split())
        if arxiv_id:
            papers.append(Paper(arxiv_id, title, f"https://arxiv.org/pdf/{arxiv_id}"))
    return papers


def get_with_retry(client: httpx.Client, url: str, **kwargs: object) -> httpx.Response | None:
    """GET with 3 tries and growing pauses (arXiv answers 429/503 when busy).

    Returns None instead of raising, so one bad paper never stops the run.
    """
    for attempt in range(3):
        try:
            resp = client.get(url, **kwargs)  # type: ignore[arg-type]
            if resp.status_code == 200:
                return resp
            print(f"  HTTP {resp.status_code} for {url}, retrying...")
        except httpx.HTTPError as exc:
            print(f"  {type(exc).__name__} for {url}, retrying...")
        time.sleep(5 * (attempt + 1))
    return None


def search(client: httpx.Client, query: str, max_results: int) -> list[Paper]:
    """Run one arXiv search query (empty list if arXiv does not answer)."""
    params: dict[str, str | int] = {
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
    }
    resp = get_with_retry(client, API, params=params)
    return parse_feed(resp.text) if resp is not None else []


def safe_name(paper: Paper) -> str:
    """File name like arxiv_2411.11029.pdf (old-style ids get '/' replaced)."""
    return f"arxiv_{paper.arxiv_id.replace('/', '_')}.pdf"


def main() -> None:
    """Search, de-duplicate, download up to --max papers, and write SOURCES.csv."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=25)
    ap.add_argument("--out", default="data/docs")
    ap.add_argument("--query", action="append", help="arXiv query; repeat to add more")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    with httpx.Client(
        timeout=60, follow_redirects=True, headers={"User-Agent": "FabMind-demo/0.1"}
    ) as client:
        chosen: dict[str, Paper] = {}
        for q in args.query or DEFAULT_QUERIES:
            for p in search(client, q, args.max):
                chosen.setdefault(p.arxiv_id, p)
            time.sleep(3)  # arXiv asks for a pause between API calls
        papers = list(chosen.values())[: args.max]

        rows = []
        for i, p in enumerate(papers, 1):
            target = out / safe_name(p)
            if not target.exists():
                resp = get_with_retry(client, p.pdf_url)
                if resp is None or not resp.content.startswith(b"%PDF"):
                    print(f"[{i}/{len(papers)}] skipped {p.arxiv_id} (download failed)")
                    continue
                target.write_bytes(resp.content)
                time.sleep(3)
            print(f"[{i}/{len(papers)}] {target.name}  {p.title[:70]}")
            rows.append(
                {
                    "file": target.name,
                    "arxiv_id": p.arxiv_id,
                    "title": p.title,
                    "url": f"https://arxiv.org/abs/{p.arxiv_id}",
                }
            )

    with (out / "SOURCES.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "arxiv_id", "title", "url"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Done: {len(rows)} papers in {out} (list in SOURCES.csv)")


if __name__ == "__main__":
    main()
