# Document folder

Put the documents FabMind should answer from here: PDF, Markdown (`.md`) or text (`.txt`).
Everything in this folder except this README is git-ignored, because papers belong to their authors.

**Demo set:** open-access papers from arXiv on wafer defects and semiconductor inspection.
Download them with:

```bash
uv run python scripts/download_papers.py --max 25
```

The script writes `SOURCES.csv` with the title, arXiv id and link of every paper.
You can also add your own published papers or open course notes.

Then build the index:

```bash
uv run python -m app.rag.ingest
```

Re-running only processes new or changed files.
