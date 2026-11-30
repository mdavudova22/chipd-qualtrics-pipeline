"""Command line: python -m cli process seasonal enrolment --source ... --out ... --mode both"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pipeline import MODES, process
from qc import QualityNotes
from surveys import ALL


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m cli")
    sub = parser.add_subparsers(dest="command", required=True)

    cmd = sub.add_parser("process", help="build cleaned output files")
    cmd.add_argument("surveys", nargs="+", choices=ALL, metavar="survey",
                     help=f"one or more of: {', '.join(ALL)}")
    cmd.add_argument("--source", required=True, help="the Qualtrics folder")
    cmd.add_argument("--out", required=True, help="output folder (created if needed)")
    cmd.add_argument("--id-column", default="CHIPDID")
    cmd.add_argument("--mode", choices=MODES, default="participant",
                     help="participant: one folder per participant; "
                          "all: every participant in <out>/all; both: write both")

    args = parser.parse_args(argv)
    out = Path(args.out)
    notes = QualityNotes()
    for survey in args.surveys:
        process(survey, Path(args.source), out, args.id_column, args.mode, notes)
    path = notes.write(out)
    print(f"Wrote {len(notes.rows)} quality check note(s) to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
