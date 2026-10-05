"""Read a Qualtrics CSV export."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def read_qualtrics_csv(path: Path) -> pd.DataFrame:
    """Read every value as text and remove Qualtrics' extra header rows.

    Qualtrics CSVs have up to three header rows: variable names (kept as column
    names), question text, and {"ImportId": ...}. The last two are removed.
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
    return df.iloc[n_header_rows:].reset_index(drop=True)