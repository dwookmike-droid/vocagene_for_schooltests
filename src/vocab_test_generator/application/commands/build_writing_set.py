from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ...vocab_load import load_normalized_vocab_csv
from ...writing_renderer import write_writing_sheet_set


def run(args: Namespace) -> int:
    return run_with_paths(args.input, args.output_dir, title=args.title, allow_empty=False, include_markdown=True)


def run_legacy(args: Namespace) -> int:
    return run_with_paths(args.input, args.output_dir, title=args.title, allow_empty=True, include_markdown=False)


def run_with_paths(input_path: Path, output_dir: Path, *, title: str, allow_empty: bool, include_markdown: bool = True) -> int:
    entries = load_normalized_vocab_csv(input_path)
    if not entries and not allow_empty:
        raise ValueError("Writing worksheets require at least one valid entry.")
    write_writing_sheet_set(entries, title=title, output_dir=output_dir, include_markdown=include_markdown)
    return 0
