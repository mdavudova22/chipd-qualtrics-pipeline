"""Cleaning steps for the CS Seasonal survey.

Each step takes (df, season) and returns df. Add a step by writing the
function and appending it to STEPS; steps run in list order, between the
shared steps in clean/common.py.
"""
from __future__ import annotations

import pandas as pd


def clean_columns(df: pd.DataFrame, season: int) -> pd.DataFrame:
    """Remove unnecessary columns"""
    columns_to_keep=['CHIPDID','StartDate', 'EndDate', 'Progress',
       'Duration (in seconds)', 'Finished', 'Group ', 'PHQ-9_1_1',
       'PHQ-9_1_2', 'PHQ-9_1_3', 'PHQ-9_1_4', 'PHQ-9_1_5', 'PHQ-9_1_6',
       'PHQ-9_1_7', 'PHQ-9_1_8', 'PHQ-9_1_9', 'PHQ-9_2 ', 'GAD-7_1_1',
       'GAD-7_1_2', 'GAD-7_1_3', 'GAD-7_1_4', 'GAD-7_1_5', 'GAD-7_1_6',
       'GAD-7_1_7', 'GAD7_2 ', 'BASIS-R_1', 'BASIS-R_2', 'BASIS-R_3',
       'BASIS-R_4']
    df=df[columns_to_keep]
    print(df.columns)
    df=df.rename(columns={'Group ':'Group', 'PHQ-9_1_1':'PHQ9_1: Anhedonia','PHQ-9_1_2':'PHQ9_2: Feeling down', 'PHQ-9_1_3':'PHQ9_3: Sleep','PHQ-9_1_4':'PHQ9_4: Tiredness', 
                          'PHQ-9_1_5':'PHQ9_5: Appetite', 'PHQ-9_1_6':'PHQ9_6: Self-esteem', 'PHQ-9_1_7':'PHQ9_7: Concentration', 'PHQ-9_1_8':'PHQ9_8: Movement', 'PHQ-9_1_9':'PHQ9_9: SuicidalThoughts', 
                          'PHQ-9_2 ':'PHQ9: Difficulty', 'GAD-7_1_1':'GAD7_1: Feeling nervous','GAD-7_1_2':'GAD7_2: Uncontrolled worrying','GAD-7_1_3':'GAD7_3: Excessive worrying','GAD-7_1_4':'GAD7_4: Trouble relaxing',
                          'GAD-7_1_5':'GAD7_5: Restlessness','GAD-7_1_6':'GAD7_6: Irritability','GAD-7_1_7':'GAD7_7: Feeling afraid','GAD7_2 ':'GAD7: Difficulty', 'BASIS-R_1':'BASIS-R_1: SpecialPowers', 
                          'BASIS-R_2':'BASIS-R_2: AuditoryHallucinations', 'BASIS-R_3':'BASIS-R_3: BeingObserved','BASIS-R_4':'BASIS-R_4: Paranoia'})
    return df

STEPS = [
    clean_columns,
]