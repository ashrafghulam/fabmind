"""Test the arXiv feed parser with a small saved feed (no network)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "download_papers", Path(__file__).parents[1] / "scripts" / "download_papers.py"
)
assert spec and spec.loader
dp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dp)

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry><id>http://arxiv.org/abs/2411.11029v1</id>
    <title>Wafer Map Defect Classification
      Using Autoencoder</title></entry>
  <entry><id>http://arxiv.org/abs/cond-mat/0102536v1</id><title>Old style id</title></entry>
</feed>"""


def test_parse_feed_reads_id_title_and_pdf_link() -> None:
    papers = dp.parse_feed(FEED)
    assert papers[0].arxiv_id == "2411.11029"
    assert papers[0].title == "Wafer Map Defect Classification Using Autoencoder"
    assert papers[0].pdf_url == "https://arxiv.org/pdf/2411.11029"


def test_old_style_ids_get_safe_file_names() -> None:
    papers = dp.parse_feed(FEED)
    assert dp.safe_name(papers[1]) == "arxiv_cond-mat_0102536v1.pdf"
