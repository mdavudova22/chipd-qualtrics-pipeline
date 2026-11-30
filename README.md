# chipd-qualtrics-pipeline

Turns raw Qualtrics CSV exports from the CHiP-D study into cleaned CSV files with standardised column names, written per participant (split by season for seasonal surveys), as one combined file per survey, or both.

## What the pipeline does

1. **Finds** every Qualtrics export under the source folder and works out its survey and season from the filename.
2. **Selects** the most recent export for each survey, or for each season of a seasonal survey.
3. **Loads** each CSV and renames every column to its `standard_name` in `Question_Dictionary.xlsx`, matched on the question text.
4. **Cleans** it: removes preview responses and Qualtrics metadata and identifying columns, then runs any survey-specific steps.
5. **Combines** the seasons, adds `season` and `source_file` columns, and drops responses with no participant ID.
6. **Writes** the output files.

## How the most recent export is found

`discovery.py` searches the source folder (including subfolders) for `*.csv` files named like:

```text
<survey name>_<date>_<HH.MM>.csv
<survey name>_<date>_<HH.MM> (1).csv     # browser duplicate suffix is allowed
```

where the date is either `September 30, 2026` (Qualtrics' format) or `2 April 2026` (older renamed files).

- **Survey type** comes from the name before the date: `retrospective`, `seasonal` (or `season N chip-d`), `clinical` + `enrol`, `clinical` + `screen`, or `enrol`.
- **Season** comes from `(SN)` or `season N` in the name.
- **Most recent** means the latest date and time *in the filename*, not the file's modified date. Seasonal surveys get the most recent export per season, and the others get one export.
- Files that don't match are listed as skipped. Missing seasons (expected: 1–4) are reported, but the run continues.

## Current functionality

**Surveys:** `enrolment`, `clinical_enrolment`, `clinical_screening` (run once), and `seasonal`, `retrospective` (seasonal).

**Column names:** `columns.py` maps each column's question text (the second header row of the export) to a `standard_name` in `Question_Dictionary.xlsx`. Matching on text rather than Qualtrics variable names is needed because some names, such as `MRI_7`, `MRI_9`, `MRI_10` and `MRI_11`, mean different questions in different surveys. Columns with no match keep their Qualtrics name and are listed in `quality_check_notes.csv`. Two columns ending up with the same name stops the run.

**Cleaning (all surveys):**
- `drop_previews`: removes responses where `DistributionChannel` is `preview`, or `ResponseType` is `Survey Preview` or `1`.
- `drop_columns`: removes Qualtrics metadata (`DistributionChannel`, `ResponseID`, `ResponseType`, `RecordedDate`, ...) and identifying columns (`IPAddress`, location, recipient name and email).
- No survey-specific steps yet; each `clean/<survey>.py` has an empty `STEPS` list.

**Output** (`--mode both`):

```text
<out>/
├── quality_check_notes.csv        # skipped files, unmatched columns, dropped rows, ...
├── <participant_id>/
│   ├── enrolment.csv              # once-only surveys
│   ├── S1/
│   │   ├── seasonal.csv
│   │   └── retrospective.csv
│   └── S2/ ...
└── all/
    ├── enrolment.csv              # every participant in one file
    └── seasonal.csv               # every participant and season
```

Files are UTF-8 with a BOM, so they open correctly in Excel.

## Setup and usage

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

```bash
python -m cli process enrolment clinical_enrolment clinical_screening seasonal retrospective \
  --source "$HOME/Documents/<Qualtrics folder>" \
  --out "$HOME/Documents/<output folder>" \
  --mode both
```

- `--mode`: `participant` (default), `all`, or `both`.
- `--id-column`: participant ID column (default `CHIPDID`).
- Keep the source and output folders outside this repository; they contain participant data.

## Code layout

| File | Purpose |
|------|---------|
| `cli.py` | Command-line entry point |
| `pipeline.py` | Runs the steps above for one survey |
| `surveys.py` | Survey names and expected seasons |
| `discovery.py` | Finds and classifies exports, picks the most recent |
| `load.py` | Reads a CSV and renames columns by question text |
| `columns.py` | Loads `Question_Dictionary.xlsx` |
| `clean/common.py` | Shared cleaning steps and per-survey dispatch |
| `clean/<survey>.py` | Survey-specific cleaning steps (`STEPS`) |
| `write.py` | Writes per-participant and combined files |

## To do

- [ ] **Questionnaire scores:** calculate totals and subscales (e.g. PHQ-9, GAD-7, BASIS-R, PSQI, MEQ). Check that response codes match each questionnaire's scoring key first, because Qualtrics codes can differ between survey copies.
- [ ] **Recalculate age:** the exported age is unreliable because of a Qualtrics export issue. Recalculate it from date of birth and the response date.
- [ ] **Merge the two enrolment surveys (possibly)):** decide whether to combine `enrolment` and `clinical_enrolment` into one file, and which answer wins when a participant appears in both with different answers.
- [ ] **Demographics export:** write a separate demographics file (one row per participant).