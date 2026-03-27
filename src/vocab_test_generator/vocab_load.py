from __future__ import annotations

import csv
from pathlib import Path
from typing import List

from .models import VocabEntry


def load_normalized_vocab_csv(path: Path) -> List[VocabEntry]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return [
            VocabEntry(
                item_no=int(row["item_no"].strip()),
                word=row["word"].strip(),
                meaning_ko=row["meaning_ko"].strip(),
                synonym=row["synonym"].strip(),
                antonym=row["antonym"].strip(),
                example_en=row["example_en"].strip(),
                example_ko=row["example_ko"].strip(),
                source_file=row["source_file"].strip(),
            )
            for row in reader
        ]
