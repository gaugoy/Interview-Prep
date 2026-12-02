#!/usr/bin/env python3
"""Find LinkedIn-sheet rows that are not yet in the LinkedIn Questions folder.

The sheet (one tab per topic) is read by the agent through the Google Sheets
connector and saved as JSON rows: [[question, date_added, source], ...]. A header
row is ignored. This script compares each row's question text with the titles, "Also asked as"
and "Skipped" lines already in the tab's file and prints only the new rows, with
the source cleaned of personal names (we record companies, never people).

Usage:
    python3 tools/linkedin_sync.py --tab RAG --rows rows.json [--json]

Exit code: 0 = nothing new, 3 = new rows found (printed), 2 = bad input.
Semantic repeats (same question, other wording) are judged by the agent, not here.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "LinkedIn Questions"

#: sheet tab name → file in LinkedIn Questions/ (tab order = file number)
TAB_FILES = {
    "ML Fundamentals": "01_ML_Fundamentals.md",
    "Deep Learning": "02_Deep_Learning.md",
    "LLM & GenAI": "03_LLM_and_GenAI.md",
    "RAG": "04_RAG.md",
    "AI Agents": "05_AI_Agents.md",
    "ML System Design": "06_ML_System_Design.md",
    "MLOps": "07_MLOps.md",
    "Stats & Probability": "08_Stats_and_Probability.md",
    "Coding for ML": "09_Coding_for_ML.md",
}

TITLE_RE = re.compile(r"^## Q\d+\.\s*(?:\((?:Easy|Medium|Hard)\)\s*)?(.+?)\s*$", re.M)
ALSO_RE = re.compile(r"(?:Also asked as|Skipped):\*\*\s*\"(.+?)\"", re.M)   # variants + deliberately skipped rows
PERSON_RE = re.compile(r"\s*\((?:post|question)[^)]*\)|\s*LinkedIn post by .+$|\bpost by [^)]+", re.I)


def norm(text: str) -> str:
    text = text.lower().replace("’", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def known_questions(path: Path) -> set[str]:
    if not path.exists():
        return set()
    md = path.read_text(encoding="utf-8")
    return {norm(t) for t in TITLE_RE.findall(md)} | {norm(t) for t in ALSO_RE.findall(md)}


def clean_source(source: str) -> str:
    """Drop who posted it; keep the company/role part if there is one."""
    s = source.strip()
    s = re.sub(r"^LinkedIn:\s*", "", s)
    s = PERSON_RE.sub("", s).strip(" -·,")
    return s or "General"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tab", required=True, choices=sorted(TAB_FILES))
    ap.add_argument("--rows", required=True, help="JSON file: [[question, date, source], ...]")
    ap.add_argument("--json", action="store_true", help="print new rows as JSON")
    a = ap.parse_args()

    try:
        rows = json.loads(Path(a.rows).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"cannot read rows: {e}", file=sys.stderr)
        return 2

    known = known_questions(FOLDER / TAB_FILES[a.tab])
    new, seen = [], set()
    for row in rows:
        if not row or not str(row[0]).strip() or norm(str(row[0])) == "question":
            continue
        q = str(row[0]).strip()
        key = norm(q)
        if key in known or key in seen:
            continue
        seen.add(key)
        date = str(row[1]).strip() if len(row) > 1 else ""
        src = str(row[2]).strip() if len(row) > 2 else ""
        new.append({"question": q, "date": date, "source_raw": src, "source_clean": clean_source(src)})

    if a.json:
        print(json.dumps(new, indent=2, ensure_ascii=False))
    else:
        print(f"{a.tab}: {len(rows)} rows, {len(known)} already covered, {len(new)} new")
        for r in new:
            print(f"- [{r['date']}] {r['question']}\n    source: {r['source_clean']}")
    return 3 if new else 0


if __name__ == "__main__":
    sys.exit(main())
