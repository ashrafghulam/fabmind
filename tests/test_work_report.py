"""Test the plan parsing and session grouping of the work report (no network)."""

import importlib.util
import sys
from datetime import date, datetime
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "work_report", Path(__file__).parents[1] / "scripts" / "work_report.py"
)
assert spec and spec.loader
wr = importlib.util.module_from_spec(spec)
sys.modules["work_report"] = wr  # dataclasses look up their module here
spec.loader.exec_module(wr)

PLAN = """# Sprint plan
## Sprint 1: RAG core (30 Nov to 13 Dec) -> v0.1
| Day | Work |
|---|---|
| Mon 30 Nov | Sprint planning; US-01 repo skeleton |
| Thu 3 to Fri 4 Dec | US-03 ingestion |
## Sprint 3: Agent depth (28 Dec to 10 Jan) -> v0.3
| Day | Work |
|---|---|
| Wed 30 Dec to Fri 1 Jan | US-17 planner |
"""


def test_parse_range_handles_month_and_year_change() -> None:
    assert wr.parse_range("Thu 3 to Fri 4 Dec") == (date(2026, 12, 3), date(2026, 12, 4))
    assert wr.parse_range("Wed 30 Dec to Fri 1 Jan") == (date(2026, 12, 30), date(2027, 1, 1))
    assert wr.parse_range("Mon 30 Nov") == (date(2026, 11, 30), date(2026, 11, 30))


def test_parse_plan_reads_sprints_and_rows(tmp_path: Path) -> None:
    path = tmp_path / "plan.md"
    path.write_text(PLAN, encoding="utf-8")
    sprints, rows = wr.parse_plan(path)
    assert [s.number for s in sprints] == [1, 3]
    assert sprints[1].end == date(2027, 1, 10) and sprints[1].release == "v0.3"
    assert [r.stories for r in rows] == [["US-01"], ["US-03"], ["US-17"]]
    assert rows[2].sprint == 3


def test_sessions_split_on_long_pause() -> None:
    t = [datetime(2026, 12, 1, h, m, tzinfo=wr.TZ) for h, m in [(12, 58), (13, 34), (23, 34)]]
    got = wr.sessions(t)
    assert len(got) == 2
    assert got[0] == (t[0], t[1])
