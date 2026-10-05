# chipd-qualtrics

Tools for turning raw Qualtrics CSV exports from the CHiP-D study into cleaned CSV files, either one folder per participant or one combined file per survey.

The pipeline:

1. **Discovers** every Qualtrics export under a source folder and works out which survey (and season) each one belongs to from its filename.
2. **Selects** the newest export for each survey, or for each season if the survey is seasonal.
3. **Loads** each CSV, removing the extra Qualtrics header rows.
4. **Cleans** it with shared steps plus any steps specific to that survey.
5. **Combines** the seasons, drops responses with no participant ID, and orders the columns.
6. **Writes** the result per participant, as one combined file, or both.

## Setup

Requires Python 3.10+ and pandas.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Supported surveys

Defined in `surveys.py`:

| Survey name          | Type     |
|----------------------|----------|
| `enrolment`          | once     |
| `clinical_enrolment` | once     |
| `clinical_screening` | once     |
| `seasonal`           | seasonal |
| `retrospective`      | seasonal |

The pipeline expects seasons 1–4 (`EXPECTED_SEASONS`). If a seasonal survey is missing a season, it prints a note and carries on.

## Command-line usage

```bash
python -m cli process <survey> [<survey> ...] --source <qualtrics folder> --out <output folder> [--mode participant|all|both] [--id-column CHIPDID]
```

| Argument      | Required | Default       | Description |
|---------------|----------|---------------|-------------|
| `surveys`     | yes      |               | One or more survey names from the table above. |
| `--source`    | yes      |               | Folder containing Qualtrics exports. Searched recursively for `*.csv`. |
| `--out`       | yes      |               | Output folder, created if needed. |
| `--mode`      | no       | `participant` | `participant`: one folder per participant. `all`: every participant in one file. `both`: write both. |
| `--id-column` | no       | `CHIPDID`     | Column that holds the participant ID. |

### Examples

Process the seasonal survey, one folder per participant:

```bash
python -m cli process seasonal --source "/path/to/Qualtrics" --out ./output
```

Process several surveys and write both layouts:

```bash
python -m cli process seasonal retrospective enrolment \
  --source "/path/to/Qualtrics" --out ./output --mode both
```

### Output layout

```text
<out>/
├── <participant_id>/        # --mode participant or both
│   ├── seasonal.csv
│   └── enrolment.csv
└── all/                     # --mode all or both
    ├── seasonal.csv
    └── enrolment.csv
```

- Files are UTF-8 with a BOM (`utf-8-sig`), so they open correctly in Excel.
- Column order is: ID column, then `season` (seasonal surveys only), then the survey columns, then `source_file` (the export each row came from).
- Rows are sorted by participant ID, then by season.
- Characters other than letters, digits, `_` and `-` in participant IDs are replaced with `_` in folder names.

## Export filename conventions

`discovery.py` only recognises files named like:

```text
<survey name>_<date>_<HH.MM>.csv
<survey name>_<date>_<HH.MM> (1).csv     # browser duplicate suffix is allowed
```

The date can be in either of these formats:

- `September 30, 2026` (Qualtrics' native format, with or without a space after the comma)
- `2 April 2026` (older renamed files)

The survey type comes from the part of the name before the date (case-insensitive):

| Name contains                                   | Survey               |
|-------------------------------------------------|----------------------|
| `retrospective`                                 | `retrospective`      |
| `seasonal`, or is exactly `season N chip-d`     | `seasonal`           |
| `clinical` and `enrol`                          | `clinical_enrolment` |
| `clinical` and `screen`                         | `clinical_screening` |
| `enrol`                                         | `enrolment`          |

The season is read from `(sN)` or `season N` in the name. CSVs that don't match these rules are skipped.

## Python API

You can also call each part of the pipeline directly, for example from a notebook.

### `pipeline.py`

#### `process(survey, source, out, id_column, mode)`

Runs the whole pipeline for one survey and writes the output files. This is what the CLI calls.

```python
from pathlib import Path
from pipeline import process

process("seasonal", Path("/path/to/Qualtrics"), Path("./output"), "CHIPDID", "both")
```

Exits with `SystemExit` if no export is found, or if the ID column is missing or gets removed during cleaning.

#### `select_exports(source, survey) -> list[tuple[int | None, ExportFile]]`

Returns the exports `process` would use, as `(season, export)` pairs. Seasonal surveys get the newest export for each season. Other surveys get one pair, `(None, newest export)`.

```python
from pipeline import select_exports

for season, export in select_exports(Path("/path/to/Qualtrics"), "seasonal"):
    print(season, export.path.name)
```

`MODES = ("participant", "all", "both")` lists the valid values for `mode`.

### `discovery.py`

#### `ExportFile`

A dataclass with the fields `path: Path`, `survey: str`, `season: int | None` and `exported_at: datetime`.

#### `find_exports(source) -> (exports, skipped)`

Searches `source` recursively for `*.csv`. Returns the recognised exports as a list of `ExportFile`, and the unrecognised files as a list of `Path`.

```python
from discovery import find_exports

exports, skipped = find_exports("/path/to/Qualtrics")
```

#### `latest_per_season(exports, survey) -> dict[int, ExportFile]`

Returns `{season: newest export}` for one seasonal survey, sorted by season.

```python
from discovery import latest_per_season

latest = latest_per_season(exports, "seasonal")
```

#### `latest_export(exports, survey) -> ExportFile | None`

Returns the newest export for a survey without seasons, or `None` if there isn't one.

```python
from discovery import latest_export

export = latest_export(exports, "enrolment")
```

#### Lower-level helpers

- `parse_export(path) -> ExportFile | None`: parses one file path.
- `classify(stem) -> (survey, season)`: gets the survey type and season from the part of the filename before the date.
- `parse_timestamp(date_text, time_text) -> datetime | None`: tries each format in `DATE_FORMATS`.

### `load.py`

#### `read_qualtrics_csv(path) -> pd.DataFrame`

Reads a Qualtrics export with every value as a string, so leading zeros and IDs stay intact. Empty cells become `NaN`. It tries `utf-8-sig` first and falls back to `cp1252`. The question-text and `{"ImportId": ...}` header rows are removed, and the variable-name row is kept as the column names.

```python
from load import read_qualtrics_csv

df = read_qualtrics_csv(export.path)
```

### `clean/`

#### `clean.common.clean(df, survey, season=None) -> pd.DataFrame`

Runs the cleaning steps for a survey in this order:

1. `drop_previews`: removes responses where `DistributionChannel` is `preview`, or `Status` is `Survey Preview` or `1`.
2. `drop_columns`: removes the Qualtrics metadata columns `DistributionChannel`, `ExternalDataReference`, `Q_DataPolicyViolations`, `RecordedDate`, `ResponseId`, `Status` and `UserLanguage`.
3. The survey's own `STEPS`, in list order.

Whenever a step changes the number of rows, it prints the before and after counts.

```python
from clean.common import clean

cleaned = clean(df, "seasonal", season=2)
```

Raises `ValueError` for an unknown survey name.

#### Survey-specific steps

| Module                        | Steps |
|-------------------------------|-------|
| `clean/seasonal.py`           | `clean_columns`: keeps the ID, timing, `Group`, PHQ-9, GAD-7 and BASIS-R columns, and renames them to descriptive names (for example `PHQ-9_1_1` becomes `PHQ9_1: Anhedonia`). |
| `clean/retrospective.py`      | `normalise_column_names`: removes whitespace before underscores and trims column names (for example `PSQI_8 _1` becomes `PSQI_8_1`). |
| `clean/enrolment.py`          | None yet. |
| `clean/clinical_enrolment.py` | None yet. A draft `clean_columns` and rename map are commented out. |
| `clean/clinical_screening.py` | None yet. |

### `write.py`

#### `write_per_participant(df, out, survey, id_column)`

Writes `out/<participant_id>/<survey>.csv` for each participant.

#### `write_all(df, out, survey, id_column)`

Writes `out/all/<survey>.csv` with every participant in one file.

#### `safe_folder_name(participant_id) -> str`

Replaces characters that aren't safe in folder names with `_`.

## Adding a cleaning step

Every step has the signature `(df: pd.DataFrame, season: int | None) -> pd.DataFrame`. For surveys that only run once, `season` is `None`.

1. Write the function in the right `clean/<survey>.py` module.
2. Add it to that module's `STEPS` list.

```python
def drop_incomplete(df: pd.DataFrame, season: int | None) -> pd.DataFrame:
    """Keep only finished responses."""
    return df.loc[df["Finished"] == "1"]

STEPS = [clean_columns, drop_incomplete]
```

Survey steps run after the shared steps in `clean/common.py`.

## Adding a new survey

1. Add the name to `ONCE` or `SEASONAL` in `surveys.py`.
2. Add a filename rule to `classify()` in `discovery.py`.
3. Create `clean/<survey>.py` with a `STEPS` list.
4. Add a branch for it in `clean()` in `clean/common.py`.

## Other files

- `test.py`: a quick script that prints which exports were recognised, which were skipped, and the latest export for each survey. Edit `SOURCE` before running it.
- `test_notebook.ipynb`: scratch notebook.
- `combine.py`, `selection.py`, `clean/recodes.py`, `tests/`: empty placeholders.