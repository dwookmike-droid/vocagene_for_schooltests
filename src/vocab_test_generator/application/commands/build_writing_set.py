from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ...vocab_load import load_normalized_vocab_csv
from ...writing_renderer import write_writing_sheet_set


def run(args: Namespace) -> int:
    return run_with_paths(args.input, args.output_dir, title=args.title)


def run_with_paths(input_path: Path, output_dir: Path, *, title: str) -> int:
    entries = load_normalized_vocab_csv(input_path)
    if not entries:
        raise ValueError("Writing worksheets require at least one valid entry.")
    write_writing_sheet_set(entries, title=title, output_dir=output_dir)
    return 0
