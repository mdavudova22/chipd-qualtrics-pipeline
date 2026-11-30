"""Read a Qualtrics CSV export."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from columns import normalise, standard_names
from qc import QualityNotes


def read_qualtrics_csv(path: Path, survey: str, notes: QualityNotes) -> pd.DataFrame:
    """Read every value as text, rename columns to standard names, and remove
    Qualtrics' extra header rows.

    Qualtrics CSVs have up to three header rows: variable names (kept as column
    names), question text, and {"ImportId": ...}. The question text is used to
    look up each column's standard name; the last two rows are then removed.
    """
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            df = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""],
                             encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"Could not decode {path.name}")

    n_header_rows = 0
    for i in range(min(2, len(df))):
        if df.iloc[i].astype(str).str.startswith('{"ImportId"').any():
            n_header_rows = i + 1
            break

    if n_header_rows == 2:
        df = rename_by_question(df, df.iloc[0], path.name, survey, notes)
    else:
        notes.add("No question text row (columns not renamed)", survey, path.name)

    return df.iloc[n_header_rows:].reset_index(drop=True)


def rename_by_question(df: pd.DataFrame, questions: pd.Series, file_name: str,
                       survey: str, notes: QualityNotes) -> pd.DataFrame:
    """Rename each column to the standard name for its question text."""
    names = standard_names()
    rename = {}
    for col in df.columns:
        std = names.get(normalise(questions[col]))
        if std:
            rename[col] = std
        else:
            notes.add("No standard column name", survey, f"{file_name}: {col}")

    df = df.rename(columns=rename)
    duplicated = df.columns[df.columns.duplicated()].tolist()
    if duplicated:
        raise ValueError(f"{file_name}: duplicate column names after renaming: {duplicated}")
    return df