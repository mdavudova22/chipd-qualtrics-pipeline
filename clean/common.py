"""Cleaning shared by every survey, and the entry point that picks survey steps.

Each step takes (df, season) and returns df. season is None for surveys that
are only run once. Shared steps run before and after the survey's own STEPS.
"""
from __future__ import annotations

import pandas as pd

from clean import clinical_enrolment, clinical_screening, enrolment, retrospective, seasonal
from qc import QualityNotes


def drop_previews(df: pd.DataFrame, season: int | None) -> pd.DataFrame:
    """Remove responses recorded from the Qualtrics survey preview."""
    preview = pd.Series(False, index=df.index)
    if "DistributionChannel" in df.columns:
        preview |= df["DistributionChannel"].str.lower().eq("preview")
    if "ResponseType" in df.columns:
        preview |= df["ResponseType"].isin(["Survey Preview", "1"])
    return df.loc[~preview]


def drop_columns(df: pd.DataFrame, season: int | None) -> pd.DataFrame:
    """Remove unnecessary and identifying Qualtrics columns"""
    columns_to_drop = ['DistributionChannel', 'ExternalDataReference', 'ExternalReference',
                       'QDataPolicyViolations', 'RecordedDate', 'ResponseID', 'ResponseType',
                       'UserLanguage', 'IPAddress', 'LocationLatitude', 'LocationLongitude',
                       'RecipientEmail', 'RecipientFirstName', 'RecipientLastName']
    return df.drop(columns=columns_to_drop, errors="ignore")

def clean(df: pd.DataFrame, survey: str, season: int | None, notes: QualityNotes) -> pd.DataFrame:
    if survey == "seasonal":
        survey_steps = seasonal.STEPS
    elif survey == "retrospective":
        survey_steps = retrospective.STEPS
    elif survey == "enrolment":
        survey_steps = enrolment.STEPS
    elif survey == "clinical_enrolment":
        survey_steps = clinical_enrolment.STEPS
    elif survey == "clinical_screening":
        survey_steps = clinical_screening.STEPS
    else:
        raise ValueError(f"No cleaning steps defined for survey '{survey}'")

    # drop_previews needs the Qualtrics metadata columns, so it runs before
    # survey steps like clean_columns remove them.
    label = f"S{season} " if season is not None else ""
    for step in [drop_previews, drop_columns, *survey_steps]:
        before = len(df)
        df = step(df, season)
        if len(df) != before:
            notes.add("Rows removed by cleaning step", survey,
                      f"{label}{step.__name__}: {before} -> {len(df)} rows")
    return df
