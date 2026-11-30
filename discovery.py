"""Find Qualtrics exports and work out which is the latest for each season."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# <name>_<date>_<HH.MM>, optionally followed by a browser duplicate suffix " (1)"
EXPORT_RE = re.compile(
    r"^(?P<stem>.+?)_" #capture everything into stem from the beginning of the string until the first underscore
    r"(?P<date>[A-Za-z]+\s+\d{1,2},\s*\d{4}|\d{1,2}\s+[A-Za-z]+\s+\d{4})" #2 types of date: either MonthName (captured through capturing as many letters as possible) + up to 2 digits (day), yyyy(4 digits) OR 2 digits + MonthName + 4 digits (for year)
    r"_(?P<time>\d{1,2}\.\d{2})" #2digits.2digits capture as time
    r"(?: \(\d+\))?$" #allow to include things like (2) for file downloads
) #create a regex object with this pattern

#%B is full month name, %d is day, %Y is 4 digit year, % is hh, %M is mm
DATE_FORMATS = (
    "%B %d, %Y %H.%M",  # Qualtrics native: September 30, 2026_11.44
    "%d %B %Y %H.%M",   # legacy renamed:   2 April 2026_04.52
)


@dataclass
class ExportFile:
    path: Path
    survey: str
    season: int | None
    exported_at: datetime

#function that takes in date and time strings, and returns a datetime object
def parse_timestamp(date_text: str, time_text: str) -> datetime | None:
    date_text = re.sub(r",\s*", ", ", date_text)
    date_text = " ".join(date_text.split())
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(f"{date_text} {time_text}", fmt)
        except ValueError:
            pass
    return None


def classify(stem: str) -> tuple[str | None, int | None]:
    """Survey type and season from the part of the filename before the date."""
    s = stem.replace("_", " ")
    s = " ".join(s.split()).lower() #split stem on whitespace, join this into one string with a single whitespace between and lower
    m = re.search(r"\(s(\d)\)", s) or re.search(r"\bseason (\d)\b", s) #looks for season name in s
    season = int(m.group(1)) if m else None
    if "retrospective" in s:
        return "retrospective", season
    if "seasonal" in s or re.fullmatch(r"season \d chip-d", s):
        return "seasonal", season
    if "clinical" in s and "enrol" in s:
        return "clinical_enrolment", None
    if "clinical" in s and "screen" in s:
        return "clinical_screening", None
    if "enrol" in s:
        return "enrolment", None
    return None, None


def parse_export(path: Path) -> ExportFile | None:
    m = EXPORT_RE.match(path.stem) #checks whether the filename without extension (path.stem) matches the EXPORT_RE object pattern
    if not m:
        return None
    exported_at = parse_timestamp(m["date"], m["time"]) #get date with parse_timestamp function from m
    survey, season = classify(m["stem"]) #get survey and season by classify function
    if exported_at is None or survey is None:
        return None
    return ExportFile(path, survey, season, exported_at)


def find_exports(source: Path) -> tuple[list[ExportFile], list[Path]]:
    """All recognised exports under source, plus the CSVs that weren't recognised."""
    exports, skipped = [], []
    for path in sorted(Path(source).rglob("*.csv")):
        export = parse_export(path)
        if export:
            exports.append(export)
        else:
            skipped.append(path)
    return exports, skipped

#makes a dictionary of latest surveys
def latest_per_season(exports: list[ExportFile], survey: str) -> dict[int, ExportFile]:
    """{season: newest export} for one survey type."""
    latest: dict[int, ExportFile] = {}
    for e in exports:
        if e.survey != survey or e.season is None:
            continue
        if e.season not in latest or e.exported_at > latest[e.season].exported_at:
            latest[e.season] = e
    return dict(sorted(latest.items()))

def latest_export(exports: list[ExportFile], survey: str) -> ExportFile | None:
    """Newest export for a survey without seasons (enrolment, clinical screener, ...), sorts based on exported_at attribute"""
    candidates = [e for e in exports if e.survey == survey]
    return max(candidates, key=lambda e: e.exported_at, default=None)

