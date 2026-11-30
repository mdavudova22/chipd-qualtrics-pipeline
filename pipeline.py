"""Find the latest exports for a survey, clean them, and write the output files."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from clean.common import clean
from discovery import ExportFile, find_exports, latest_export, latest_per_season
from load import read_qualtrics_csv
from qc import QualityNotes
from surveys import EXPECTED_SEASONS, SEASONAL
from write import write_all, write_per_participant

MODES = ("participant", "all", "both")


def select_exports(source: Path, survey: str,
                   notes: QualityNotes) -> list[tuple[int | None, ExportFile]]:
    """[(season, export)]: the newest export per season, or one newest export."""
    exports, skipped = find_exports(source)
    for path in skipped:
        notes.add("Skipped file (not a recognised export)", "", str(path))
    if survey in SEASONAL:
        latest = latest_per_season(exports, survey)
        if not latest:
            raise SystemExit(f"No {survey} exports found under {source}")
        for season in sorted(EXPECTED_SEASONS - set(latest)):
            notes.add("Missing season", survey, f"No export found for season {season}")
        return list(latest.items())

    export = latest_export(exports, survey)
    if export is None:
        raise SystemExit(f"No {survey} export found under {source}")
    return [(None, export)]


def process(survey: str, source: Path, out: Path, id_column: str, mode: str,
            notes: QualityNotes) -> None:
    seasonal = survey in SEASONAL
    frames = []
    for season, export in select_exports(source, survey, notes):
        label = f"S{season}" if seasonal else survey
        print(f"{label}: {export.path.parent.name}/{export.path.name}")
        df = read_qualtrics_csv(export.path, survey, notes)
        if id_column not in df.columns:
            raise SystemExit(f"ID column '{id_column}' not found in {export.path.name}")
        df = clean(df, survey, season, notes)
        if id_column not in df.columns:
            raise SystemExit(f"ID column '{id_column}' was removed while cleaning {survey}")
        if seasonal:
            df["season"] = season
        df["source_file"] = export.path.name
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True, sort=False)

    no_id = combined[id_column].isna()
    if no_id.any():
        notes.add("Responses with no participant ID (dropped)", survey,
                  f"{int(no_id.sum())} response(s)")
        combined = combined.loc[~no_id]

    first = [id_column, "season"] if seasonal else [id_column]
    last = ["source_file"]
    middle = [c for c in combined.columns if c not in first + last]
    combined = combined[first + middle + last].sort_values(first, kind="stable")

    if mode in ("participant", "both"):
        write_per_participant(combined, out, survey, id_column)
    if mode in ("all", "both"):
        write_all(combined, out, survey, id_column)
