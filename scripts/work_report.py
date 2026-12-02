"""Build the FabMind project status workbook (docs/reports/FabMind_Status_Report.xlsx).

Everything comes from records, not memory:
- GitHub issues and pull requests (public API, no token needed)
- git commits in this clone
- docs/sprint_plan.md (the plan), docs/devlog.md (what was done)
- docs/blockers.csv (problems and fixes), docs/timesheet.csv (hours, optional)

Hours: a day listed in timesheet.csv uses that number. Otherwise the hours are
estimated from commit and GitHub activity times and marked "est.".

Run: uv run --with openpyxl python scripts/work_report.py
"""

from __future__ import annotations

import argparse
import csv
import re
import subprocess
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

REPO = "ashrafghulam/fabmind"
OWNER = "Ghulam Ashraf"
TZ = timezone(timedelta(hours=8))  # Asia/Taipei
MONTHS = {"Nov": 11, "Dec": 12, "Jan": 1}
STORY_RE = re.compile(r"US-\d{2}")
SESSION_GAP = timedelta(hours=2)  # a longer pause starts a new work session
LEAD_IN = timedelta(minutes=30)  # work before the first recorded event of a session

TEAL = "0F766E"
HEAD_FILL = PatternFill("solid", fgColor=TEAL)
ZEBRA = PatternFill("solid", fgColor="F1F5F9")
STATUS_FILL = {
    "Done": "DCFCE7",
    "Done early": "BBF7D0",
    "Ahead": "BBF7D0",
    "On track": "DCFCE7",
    "In progress": "FEF9C3",
    "Behind": "FEE2E2",
    "Not started": "FFFFFF",
    "Next": "E0F2FE",
}
THIN = Side(style="thin", color="CBD5E1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


# ---------- data ----------


@dataclass
class PlanRow:
    """One row of the day-by-day sprint plan."""

    sprint: int
    start: date
    end: date
    work: str
    stories: list[str]


@dataclass
class Sprint:
    """A sprint header from the plan."""

    number: int
    name: str
    start: date
    end: date
    release: str


@dataclass
class Story:
    """A user story (GitHub issue) with its delivery record."""

    sid: str
    title: str
    issue: int
    epic: str
    points: int
    release: str
    opened: datetime
    closed: datetime | None
    planned_finish: date | None = None
    prs: list[dict[str, object]] = field(default_factory=list)


@dataclass
class Commit:
    """One git commit."""

    sha: str
    when: datetime
    subject: str


def to_date(day: int, month: str) -> date:
    """Plan dates have no year: Nov/Dec are 2026, Jan is 2027."""
    m = MONTHS[month]
    return date(2027 if m == 1 else 2026, m, day)


def parse_range(text: str) -> tuple[date, date]:
    """Parse 'Thu 3 to Fri 4 Dec', 'Wed 30 Dec to Fri 1 Jan' or 'Mon 30 Nov'."""
    parts = re.findall(r"(\d{1,2})(?:\s+(Nov|Dec|Jan))?", text)
    end_day, end_month = parts[-1]
    end = to_date(int(end_day), end_month)
    start_day, start_month = parts[0]
    start = to_date(int(start_day), start_month or end_month)
    return start, end


def parse_plan(path: Path) -> tuple[list[Sprint], list[PlanRow]]:
    """Read sprints and day rows from docs/sprint_plan.md."""
    sprints: list[Sprint] = []
    rows: list[PlanRow] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"## Sprint (\d+): (.+?) \((.+?)\) -> (v[\d.]+)", line)
        if head:
            start, end = parse_range(head.group(3))
            sprints.append(Sprint(int(head.group(1)), head.group(2), start, end, head.group(4)))
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if sprints and len(cells) == 2 and re.match(r"[A-Z][a-z]{2} \d", cells[0]):
            start, end = parse_range(cells[0])
            stories = STORY_RE.findall(cells[1])
            rows.append(PlanRow(sprints[-1].number, start, end, cells[1], stories))
    return sprints, rows


def parse_devlog(path: Path) -> dict[date, list[str]]:
    """Map each date to its devlog lines."""
    notes: dict[date, list[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- (\d{4}-\d{2}-\d{2}): (.+)", line)
        if m:
            notes.setdefault(date.fromisoformat(m.group(1)), []).append(m.group(2))
    return notes


def read_csv(path: Path) -> list[dict[str, str]]:
    """Read a CSV file into dicts; a missing file gives an empty list."""
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def git_commits(repo_dir: Path) -> list[Commit]:
    """Commits on the current branch, oldest first."""
    out = subprocess.run(
        ["git", "log", "--reverse", "--format=%h|%aI|%s"],
        cwd=repo_dir,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    commits = []
    for line in out.splitlines():
        sha, when, subject = line.split("|", 2)
        commits.append(Commit(sha, datetime.fromisoformat(when).astimezone(TZ), subject))
    return commits


def ts(value: object) -> datetime | None:
    """GitHub ISO time string to Taipei time."""
    if not value:
        return None
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(TZ)


def fetch_github(client: httpx.Client) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Fetch all issues and pull requests of the repo."""

    def get(kind: str) -> list[dict[str, object]]:
        r = client.get(
            f"https://api.github.com/repos/{REPO}/{kind}", params={"state": "all", "per_page": 100}
        )
        r.raise_for_status()
        data: list[dict[str, object]] = r.json()
        return data

    issues = [i for i in get("issues") if "pull_request" not in i]
    return issues, get("pulls")


def build_stories(
    issues: list[dict[str, object]], prs: list[dict[str, object]], plan: list[PlanRow]
) -> list[Story]:
    """Join issues, pull requests and the plan into one story list."""
    stories = []
    for i in issues:
        title = str(i["title"])
        sid_match = STORY_RE.match(title)
        if not sid_match:
            continue
        body = str(i.get("body") or "")
        pts = re.search(r"Story points\W*(\d+)", body)
        labels = i.get("labels") or []
        milestone = i.get("milestone") or {}
        assert isinstance(labels, list) and isinstance(milestone, dict)
        stories.append(
            Story(
                sid=sid_match.group(0),
                title=title.split(":", 1)[1].strip(),
                issue=int(str(i["number"])),
                epic=", ".join(str(lb["name"]) for lb in labels),
                points=int(pts.group(1)) if pts else 2,  # US-01 has no points line; SRS says 2
                release=str(milestone.get("title", "")),
                opened=ts(i["created_at"]) or datetime.now(TZ),
                closed=ts(i.get("closed_at")),
            )
        )
    for s in stories:
        finishes = [row.end for row in plan if s.sid in row.stories]
        s.planned_finish = max(finishes) if finishes else None
        s.prs = [p for p in prs if s.sid in str(p["title"]) or s.sid in branch(p).upper()]
    return sorted(stories, key=lambda s: s.sid)


def branch(pr: dict[str, object]) -> str:
    """Name of the branch a pull request comes from."""
    head = pr.get("head")
    return str(head.get("ref", "")) if isinstance(head, dict) else ""


def sessions(events: list[datetime]) -> list[tuple[datetime, datetime]]:
    """Group event times into work sessions split by long pauses."""
    out: list[tuple[datetime, datetime]] = []
    for t in sorted(events):
        if out and t - out[-1][1] <= SESSION_GAP:
            out[-1] = (out[-1][0], t)
        else:
            out.append((t, t))
    return out


def story_status(s: Story, today: date) -> str:
    """Done / Done early / In progress / Behind / Not started."""
    if s.closed:
        if s.planned_finish and s.closed.date() < s.planned_finish:
            return "Done early"
        return "Done"
    if s.planned_finish and today > s.planned_finish:
        return "Behind"
    if s.prs:
        return "In progress"
    return "Not started"


# ---------- sheet helpers ----------


def header(ws: Worksheet, row: int, titles: list[str], widths: list[int]) -> None:
    """Write a styled header row and set column widths."""
    for col, (t, w) in enumerate(zip(titles, widths, strict=True), start=1):
        c = ws.cell(row=row, column=col, value=t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD_FILL
        c.alignment = Alignment(vertical="center", wrap_text=True)
        c.border = BORDER
        ws.column_dimensions[get_column_letter(col)].width = w
    ws.freeze_panes = f"A{row + 1}"


def put_rows(
    ws: Worksheet, start: int, rows: list[list[Any]], status_col: int | None = None
) -> None:
    """Write data rows with borders, wrapping, zebra stripes and status colours."""
    for r, values in enumerate(rows, start=start):
        for col, v in enumerate(values, start=1):
            c = ws.cell(row=r, column=col, value=v)
            c.border = BORDER
            c.alignment = Alignment(vertical="top", wrap_text=True)
            if (r - start) % 2:
                c.fill = ZEBRA
            if isinstance(v, datetime):
                c.number_format = "yyyy-mm-dd hh:mm"
            elif isinstance(v, date):
                c.number_format = "yyyy-mm-dd"
        if status_col:
            c = ws.cell(row=r, column=status_col)
            colour = STATUS_FILL.get(str(c.value).split(" ")[0] if c.value else "", None)
            colour = STATUS_FILL.get(str(c.value), colour)
            if colour:
                c.fill = PatternFill("solid", fgColor=colour)
    if rows:
        ws.auto_filter.ref = (
            f"A{start - 1}:{get_column_letter(len(rows[0]))}{start + len(rows) - 1}"
        )


def title_block(ws: Worksheet, title: str, subtitle: str) -> None:
    """Sheet title in row 1 and a source note in row 2."""
    ws["A1"] = title
    ws["A1"].font = Font(bold=True, size=16, color=TEAL)
    ws["A2"] = subtitle
    ws["A2"].font = Font(italic=True, color="64748B")


# ---------- report ----------


def build(repo_dir: Path, out: Path, today: date) -> Path:
    """Collect all records and write the workbook."""
    docs = repo_dir / "docs"
    sprints, plan = parse_plan(docs / "sprint_plan.md")
    devlog = parse_devlog(docs / "devlog.md")
    blockers = read_csv(docs / "blockers.csv")
    timesheet = {date.fromisoformat(r["date"]): r for r in read_csv(docs / "timesheet.csv")}
    commits = git_commits(repo_dir)
    with httpx.Client(timeout=30, headers={"Accept": "application/vnd.github+json"}) as client:
        issues, prs = fetch_github(client)
    stories = build_stories(issues, prs, plan)
    total_points = sum(s.points for s in stories)
    start_day = sprints[0].start
    as_of = datetime.now(TZ).strftime("%Y-%m-%d %H:%M")

    # events per day: commits, PRs opened/merged, issues closed
    events: dict[date, list[datetime]] = {}
    for c in commits:
        events.setdefault(c.when.date(), []).append(c.when)
    for p in prs:
        for key in ("created_at", "merged_at"):
            t = ts(p.get(key))
            if t:
                events.setdefault(t.date(), []).append(t)
    for s in stories:
        if s.closed:
            events.setdefault(s.closed.date(), []).append(s.closed)

    wb = Workbook()

    # ----- Summary -----
    ws = wb.active
    assert ws is not None
    ws.title = "Summary"
    title_block(
        ws,
        "FabMind: project status report",
        f"Owner: {OWNER}  |  As of {as_of} (Taipei)  |  Source: GitHub {REPO}, git log, docs/",
    )
    done = [s for s in stories if s.closed]
    points_done = sum(s.points for s in done)
    current = next((sp for sp in sprints if sp.start <= today <= sp.end), sprints[-1])
    planned_by_today = [s for s in stories if s.planned_finish and s.planned_finish <= today]
    behind = [s for s in planned_by_today if not s.closed]
    early = [s for s in stories if story_status(s, today) == "Done early"]
    schedule = "Behind" if behind else ("Ahead" if early else "On track")
    kpis: list[list[object]] = [
        ["Project period", f"{sprints[0].start:%d %b %Y} to {sprints[-1].end:%d %b %Y}"],
        [
            "Current sprint",
            f"Sprint {current.number}: {current.name} "
            f"({current.start:%d %b} to {current.end:%d %b}) -> {current.release}",
        ],
        ["Stories done", f"{len(done)} of {len(stories)}"],
        [
            "Story points done",
            f"{points_done} of {total_points} ({points_done / total_points:.0%})",
        ],
        [
            "Schedule",
            schedule
            + (
                f": {', '.join(s.sid for s in early)} finished before plan"
                if early and not behind
                else ""
            )
            + (f": late {', '.join(s.sid for s in behind)}" if behind else ""),
        ],
        ["Commits / PRs merged", f"{len(commits)} / {sum(1 for p in prs if p.get('merged_at'))}"],
        ["Open blockers", str(sum(1 for b in blockers if b["status"].lower() != "resolved"))],
        ["Next story", next((f"{s.sid}: {s.title}" for s in stories if not s.closed), "None")],
    ]
    header(ws, 4, ["Item", "Value"], [26, 90])
    put_rows(ws, 5, kpis, status_col=None)
    ws.cell(row=9, column=2).fill = PatternFill(
        "solid", fgColor=STATUS_FILL.get(schedule, "FFFFFF")
    )
    note_row = 5 + len(kpis) + 1
    ws.cell(row=note_row, column=1, value="Sheets").font = Font(bold=True)
    for k, (name, what) in enumerate(
        [
            (
                "Daily Report",
                "One row per day: plan, work done, commits, PRs, hours, status, blockers",
            ),
            ("Sprint Report", "Per sprint: goal, points planned vs done, status; burn-down chart"),
            ("Story Tracker", "Every user story: issue, PR, planned vs actual finish, status"),
            ("Schedule", "The day-by-day plan with its status today"),
            ("Pull Requests", "Opened, merged and time open for every PR"),
            ("Commits", "Every commit with time, type and story"),
            ("Blockers", "Problems met, their impact and the fix"),
        ],
        start=note_row + 1,
    ):
        ws.cell(row=k, column=1, value=name)
        ws.cell(row=k, column=2, value=what)

    # ----- Daily Report -----
    ws = wb.create_sheet("Daily Report")
    title_block(
        ws,
        "Daily report",
        "Hours: from docs/timesheet.csv when given, otherwise estimated from activity times (est.)",
    )
    header(
        ws,
        4,
        [
            "Date",
            "Day",
            "Sprint",
            "Planned work",
            "Work done",
            "Stories",
            "Commits",
            "PRs merged",
            "Issues closed",
            "Active time (Taipei)",
            "Hours",
            "Schedule",
            "Blockers met",
            "Owner",
        ],
        [12, 6, 8, 34, 60, 10, 30, 12, 12, 18, 9, 11, 40, 14],
    )
    rows: list[list[object]] = []
    day = start_day
    while day <= today:
        sp = next((x for x in sprints if x.start <= day <= x.end), None)
        planned = "; ".join(r.work for r in plan if r.start <= day <= r.end) or "-"
        day_commits = [
            c for c in commits if c.when.date() == day and not c.subject.startswith("Merge")
        ]
        merged = [p for p in prs if (t := ts(p.get("merged_at"))) and t.date() == day]
        closed = [s for s in stories if s.closed and s.closed.date() == day]
        sess = sessions(events.get(day, []))
        window = ", ".join(f"{a:%H:%M}-{b:%H:%M}" for a, b in sess) or "-"
        if day in timesheet:
            hours: object = float(timesheet[day]["hours"])
        elif sess:
            est = sum(((b - a) + LEAD_IN).total_seconds() for a, b in sess) / 3600
            hours = f"{round(est * 2) / 2:.1f} est."
        else:
            hours = 0
        touched = sorted(
            {sid for c in day_commits for sid in STORY_RE.findall(c.subject)}
            | {s.sid for s in closed}
        )
        due = [s for s in stories if s.planned_finish and s.planned_finish <= day]
        late = [s for s in due if not s.closed or s.closed.date() > day]
        ahead = [
            s
            for s in stories
            if s.closed and s.closed.date() <= day and s.planned_finish and s.planned_finish > day
        ]
        status = "Behind" if late else ("Ahead" if ahead else "On track")
        work = devlog.get(day) or [c.subject for c in day_commits]
        rows.append(
            [
                day,
                f"{day:%a}",
                f"S{sp.number}" if sp else "-",
                planned,
                "\n".join(f"- {w}" for w in work) or "No recorded work",
                ", ".join(touched) or "-",
                "\n".join(f"{c.sha} {c.subject[:60]}" for c in day_commits) or "-",
                ", ".join(f"#{p['number']}" for p in merged) or "-",
                ", ".join(f"#{s.issue} {s.sid}" for s in closed) or "-",
                window,
                hours,
                status,
                "\n".join(
                    f"- {b['problem']} -> {b['fix']}"
                    for b in blockers
                    if b["date"] == day.isoformat()
                )
                or "-",
                OWNER,
            ]
        )
        day += timedelta(days=1)
    put_rows(ws, 5, rows, status_col=12)

    # ----- Sprint Report -----
    ws = wb.create_sheet("Sprint Report")
    title_block(ws, "Sprint report", "Points from the GitHub issues; plan from docs/sprint_plan.md")
    header(
        ws,
        4,
        [
            "Sprint",
            "Dates",
            "Goal",
            "Release",
            "Stories",
            "Stories done",
            "Points",
            "Points done",
            "% done",
            "Status",
        ],
        [8, 22, 36, 9, 40, 22, 8, 11, 8, 13],
    )
    srows: list[list[object]] = []
    for sp in sprints:
        sp_stories = sorted({sid for r in plan if r.sprint == sp.number for sid in r.stories})
        objs = [s for s in stories if s.sid in sp_stories]
        pts = sum(s.points for s in objs)
        pts_done = sum(s.points for s in objs if s.closed)
        if pts and pts_done == pts:
            st = "Done"
        elif today < sp.start:
            st = "Not started"
        elif today > sp.end:
            st = "Behind"
        else:
            st = "In progress"
        srows.append(
            [
                f"Sprint {sp.number}",
                f"{sp.start:%d %b} to {sp.end:%d %b %Y}",
                sp.name,
                sp.release,
                ", ".join(sp_stories),
                ", ".join(s.sid for s in objs if s.closed) or "-",
                pts,
                pts_done,
                f"{pts_done / pts:.0%}" if pts else "-",
                st,
            ]
        )
    put_rows(ws, 5, srows, status_col=10)

    # burn-down: remaining points per day vs an ideal straight line
    bd_row = 5 + len(srows) + 2
    ws.cell(row=bd_row, column=1, value="Burn-down (all sprints)").font = Font(
        bold=True, size=13, color=TEAL
    )
    header_row = bd_row + 1
    for col, name in enumerate(["Date", "Remaining points", "Ideal"], start=1):
        c = ws.cell(row=header_row, column=col, value=name)
        c.font = Font(bold=True)
    end_day = sprints[-1].end
    span = (end_day - start_day).days
    day, r = start_day, header_row + 1
    while day <= end_day:
        remaining = total_points - sum(
            s.points for s in stories if s.closed and s.closed.date() <= day
        )
        ws.cell(row=r, column=1, value=day).number_format = "dd mmm"
        if day <= today:
            ws.cell(row=r, column=2, value=remaining)
        ws.cell(row=r, column=3, value=round(total_points * (1 - (day - start_day).days / span), 1))
        day += timedelta(days=1)
        r += 1
    chart = LineChart()
    chart.title = "Story points remaining"
    chart.y_axis.title = "Points"
    chart.height, chart.width = 9, 22
    data = Reference(ws, min_col=2, max_col=3, min_row=header_row, max_row=r - 1)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=header_row + 1, max_row=r - 1))
    ws.add_chart(chart, f"E{bd_row}")

    # ----- Story Tracker -----
    ws = wb.create_sheet("Story Tracker")
    title_block(ws, "Story tracker", "One row per user story (GitHub issue)")
    header(
        ws,
        4,
        [
            "Story",
            "Title",
            "Epic",
            "Points",
            "Release",
            "Issue",
            "Planned finish",
            "Work started (PR opened)",
            "Closed",
            "PR",
            "Status",
            "Owner",
        ],
        [8, 42, 26, 7, 9, 7, 13, 20, 18, 7, 12, 14],
    )
    trows: list[list[object]] = []
    for s in stories:
        pr_open = min((t for p in s.prs if (t := ts(p.get("created_at")))), default=None)
        trows.append(
            [
                s.sid,
                s.title,
                s.epic,
                s.points,
                s.release,
                f"#{s.issue}",
                s.planned_finish,
                pr_open.replace(tzinfo=None) if pr_open else "-",
                s.closed.replace(tzinfo=None) if s.closed else "-",
                ", ".join(f"#{p['number']}" for p in s.prs) or "-",
                story_status(s, today),
                OWNER,
            ]
        )
    put_rows(ws, 5, trows, status_col=11)

    # ----- Schedule -----
    ws = wb.create_sheet("Schedule")
    title_block(
        ws,
        "Schedule: plan vs actual",
        "Status of every planned day, updated each time the report is built",
    )
    header(
        ws,
        4,
        ["Sprint", "Start", "End", "Planned work", "Stories", "Actual finish", "Status"],
        [8, 12, 12, 60, 14, 14, 13],
    )
    prow: list[list[object]] = []
    by_id = {s.sid: s for s in stories}
    for row in plan:
        objs = [by_id[x] for x in row.stories if x in by_id]
        if objs and all(o.closed for o in objs):
            finish = max(o.closed for o in objs if o.closed).date()
            st = "Done early" if finish < row.start else "Done"
        elif objs:
            finish = None
            st = (
                "Behind"
                if today > row.end
                else ("In progress" if row.start <= today else "Not started")
            )
        else:  # planning / review days with no story
            finish = None
            st = (
                "Done"
                if today > row.end
                else ("In progress" if row.start <= today else "Not started")
            )
        prow.append(
            [
                f"S{row.sprint}",
                row.start,
                row.end,
                row.work,
                ", ".join(row.stories) or "-",
                finish or "-",
                st,
            ]
        )
    put_rows(ws, 5, prow, status_col=7)

    # ----- Pull Requests -----
    ws = wb.create_sheet("Pull Requests")
    title_block(ws, "Pull requests", "Every change reached main through a pull request with CI")
    header(
        ws,
        4,
        ["PR", "Title", "Branch", "Opened", "Merged", "Hours open", "Status"],
        [6, 70, 24, 18, 18, 11, 10],
    )
    rrows: list[list[object]] = []
    for p in sorted(prs, key=lambda x: int(str(x["number"]))):
        o, m = ts(p.get("created_at")), ts(p.get("merged_at"))
        rrows.append(
            [
                f"#{p['number']}",
                str(p["title"]),
                branch(p),
                o.replace(tzinfo=None) if o else "-",
                m.replace(tzinfo=None) if m else "-",
                round((m - o).total_seconds() / 3600, 1) if o and m else "-",
                "Merged" if m else str(p["state"]).capitalize(),
            ]
        )
    put_rows(ws, 5, rrows)

    # ----- Commits -----
    ws = wb.create_sheet("Commits")
    title_block(ws, "Commits", "From git log on main")
    header(
        ws,
        4,
        ["Commit", "Time (Taipei)", "Type", "Story", "Message", "Author"],
        [10, 18, 9, 9, 90, 16],
    )
    crows: list[list[object]] = []
    for c in commits:
        kind = c.subject.split(":", 1)[0] if ":" in c.subject else "merge"
        crows.append(
            [
                c.sha,
                c.when.replace(tzinfo=None),
                kind,
                ", ".join(STORY_RE.findall(c.subject)) or "-",
                c.subject,
                OWNER,
            ]
        )
    put_rows(ws, 5, crows)

    # ----- Blockers -----
    ws = wb.create_sheet("Blockers")
    title_block(ws, "Blockers and fixes", "From docs/blockers.csv")
    header(ws, 4, ["Date", "Story", "Problem", "Impact", "Fix", "Status"], [12, 8, 46, 32, 60, 11])
    put_rows(
        ws,
        5,
        [
            [
                date.fromisoformat(b["date"]),
                b["story"],
                b["problem"],
                b["impact"],
                b["fix"],
                b["status"],
            ]
            for b in blockers
        ],
        status_col=6,
    )

    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    return out


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default="docs/reports/FabMind_Status_Report.xlsx")
    parser.add_argument("--today", help="report date YYYY-MM-DD (default: today in Taipei)")
    args = parser.parse_args()
    today = date.fromisoformat(args.today) if args.today else datetime.now(TZ).date()
    path = build(Path("."), Path(args.out), today)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
