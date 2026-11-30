"""Write cleaned survey data to CSV, per participant or all together."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

ALL_FOLDER = "all"


def safe_folder_name(participant_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(participant_id))


def write_per_participant(df: pd.DataFrame, out: Path, survey: str, id_column: str) -> None:
    """out/<participant>/<survey>.csv"""
    n = 0
    if "season" in df.columns:
        group_columns = [id_column, "season"]
    else:
        group_columns = [id_column]
    for key, rows in df.groupby(group_columns):
        folder = out / safe_folder_name(key[0])
        if len(key) == 2:
            folder = folder / f"S{key[1]}"
        folder.mkdir(parents=True, exist_ok=True)
        rows.to_csv(folder / f"{survey}.csv", index=False, encoding="utf-8-sig")
        n += 1
    print(f"Wrote {survey}.csv for {n} participant(s) to {out}")


def write_all(df: pd.DataFrame, out: Path, survey: str, id_column: str) -> None:
    """out/all/<survey>.csv with every participant in one file."""
    folder = out / ALL_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{survey}.csv"
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"Wrote {path} ({df[id_column].nunique()} participant(s), {len(df)} row(s))")
