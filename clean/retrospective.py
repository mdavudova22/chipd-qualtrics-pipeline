"""Cleaning steps for the Retrospective survey.

Each step takes (df, season) and returns df. Add a step by writing the
function and appending it to STEPS; steps run in list order, between the
shared steps in clean/common.py.
"""
from __future__ import annotations
import re
def normalise_column_names(df: pd.DataFrame, season: int | None) -> pd.DataFrame:
    """Fix inconsistent column names"""
    df.columns = [re.sub(r"\s+_", "_", c).strip() for c in df.columns]
    return df

STEPS = [normalise_column_names]
