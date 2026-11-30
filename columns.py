"""Map Qualtrics question text to the standard column names in Question_Dictionary.xlsx."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

DICTIONARY = Path(__file__).parent / "Question_Dictionary.xlsx"


def normalise(text: str) -> str:
    return " ".join(str(text).split()).lower()


@lru_cache
def standard_names() -> dict[str, str]:
    d = pd.read_excel(DICTIONARY, sheet_name="Sheet1", dtype=str)
    return {normalise(q): name for q, name in zip(d["question_example"], d["standard_name"])}