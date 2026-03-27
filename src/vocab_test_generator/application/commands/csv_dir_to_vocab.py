from __future__ import annotations

import csv
import sys
from argparse import Namespace
from pathlib import Path

from ..options import VOCAB_CSV_HEADER
from ...csv_ingest import detect_missing_item_numbers, load_vocab_entries_from_csv_dir


def run(args: Namespace) -> int:
    return run_with_paths(
        args.input_dir,
        args.output,
        expected_start=args.expected_start,
        expected_end=args.expected_end,
        fail_on_gap=args.fail_on_gap,
    )


def run_with_paths(
    input_dir: Path,
    output_path: Path,
    *,
    expected_start: int | None = None,
    expected_end: int | None = None,
    fail_on_gap: bool = False,
) -> int:
    entries = load_vocab_entries_from_csv_dir(input_dir)
    missing_numbers = detect_missing_item_numbers(entries, expected_start, expected_end)
    if missing_numbers:
        warning = _format_gap_warning(missing_numbers)
        print(f"Warning: missing item numbers detected: {warning}", file=sys.stderr)
        if fail_on_gap:
            return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(VOCAB_CSV_HEADER)
        for entry in entries:
            writer.writerow(entry.as_csv_row())
    return 0


def _format_gap_warning(missing_numbers: list[int]) -> str:
    ranges: list[str] = []
    start = missing_numbers[0]
    end = missing_numbers[0]
    for item_no in missing_numbers[1:]:
        if item_no == end + 1:
            end = item_no
            continue
        ranges.append(_format_range(start, end))
        start = end = item_no
    ranges.append(_format_range(start, end))
    return ", ".join(ranges)


def _format_range(start: int, end: int) -> str:
    if start == end:
        return str(start)
    return f"{start}-{end}"

