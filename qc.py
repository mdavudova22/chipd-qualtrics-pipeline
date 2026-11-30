"""Collect quality check notes during a run and write them to one CSV."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

NOTES_FILE = "quality_check_notes.csv"


class QualityNotes:
    def __init__(self) -> None:
        self.rows: list[dict[str, str]] = []

    def add(self, check: str, survey: str, detail: str) -> None:
        row = {"check": check, "survey": survey, "detail": detail}
        if row not in self.rows:
            self.rows.append(row)

    def write(self, out: Path) -> Path:
        out.mkdir(parents=True, exist_ok=True)
        path = out / NOTES_FILE
        df = pd.DataFrame(self.rows, columns=["check", "survey", "detail"])
        df.to_csv(path, index=False, encoding="utf-8-sig")
        return path
