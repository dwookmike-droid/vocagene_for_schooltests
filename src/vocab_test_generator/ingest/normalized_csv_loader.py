from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Sequence

from ..domain.vocab import VocabEntry


REQUIRED_COLUMNS = [
    "item_no",
    "word",
    "meaning_ko",
    "synonym",
    "antonym",
    "example_en",
    "example_ko",
    "source_file",
]
REQUIRED_NON_EMPTY_COLUMNS = ["item_no", "word", "meaning_ko", "source_file"]


def load_normalized_vocab_csv(path: Path) -> List[VocabEntry]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)

    validate_normalized_vocab_rows(path, reader.fieldnames or [], rows)
    return [_build_vocab_entry(path, row, row_number) for row_number, row in enumerate(rows, start=2)]


def validate_normalized_vocab_rows(
    path: Path,
    fieldnames: Sequence[str],
    rows: Sequence[Dict[str, str]],
) -> None:
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in fieldnames]
    if missing_columns:
        raise ValueError(f"Missing required columns in {path.name}: {', '.join(missing_columns)}")

    for row_number, row in enumerate(rows, start=2):
        for column in REQUIRED_NON_EMPTY_COLUMNS:
            value = row.get(column, "")
            if value is None or not value.strip():
                raise ValueError(
                    f"Blank required value in {path.name} row {row_number}: {column}"
                )


def _build_vocab_entry(path: Path, row: Dict[str, str], row_number: int) -> VocabEntry:
    item_no = row["item_no"].strip()
    try:
        parsed_item_no = int(item_no)
    except ValueError as error:
        raise ValueError(f"Invalid item_no in {path.name} row {row_number}: {item_no}") from error

    return VocabEntry(
        item_no=parsed_item_no,
        word=row["word"].strip(),
        meaning_ko=row["meaning_ko"].strip(),
        synonym=row["synonym"].strip(),
        antonym=row["antonym"].strip(),
        example_en=row["example_en"].strip(),
        example_ko=row["example_ko"].strip(),
        source_file=row["source_file"].strip(),
    )
