from __future__ import annotations

import csv
from argparse import Namespace
from pathlib import Path

from ..options import REVIEW_CSV_HEADER
from ...parser import parse_raw_text_to_review_rows


def run(args: Namespace) -> int:
    return run_with_paths(args.input, args.output)


def run_with_paths(input_path: Path, output_path: Path) -> int:
    rows = parse_raw_text_to_review_rows(input_path.read_text(encoding="utf-8"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(REVIEW_CSV_HEADER)
        for row in rows:
            writer.writerow(row.as_csv_row())
    return 0

