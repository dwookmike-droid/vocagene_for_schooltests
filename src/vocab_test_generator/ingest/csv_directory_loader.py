from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Optional

from ..domain.vocab import VocabEntry


FIELD_ALIASES = {
    "item_no": ["번호"],
    "word": ["영어", "영어 단어"],
    "meaning_ko": ["한글", "한글 뜻"],
    "synonym": ["동의어", "동의어 (2개)"],
    "antonym": ["반의어", "반의어 (1개)"],
    "example_en": ["본문 속 문장 (영어)"],
    "example_ko": ["본문 문장 (한글)"],
}


def load_vocab_entries_from_csv_dir(input_dir: Path) -> List[VocabEntry]:
    return load_vocab_entries_from_csv_paths(sorted(input_dir.glob("*.csv")))


def load_vocab_entries_from_csv_file(path: Path) -> List[VocabEntry]:
    return load_vocab_entries_from_csv_paths([path])


def load_vocab_entries_from_csv_paths(paths: List[Path]) -> List[VocabEntry]:
    entries: List[VocabEntry] = []
    seen_item_numbers: Dict[int, str] = {}

    for path in sorted(paths):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            field_map = _resolve_field_map(path, reader.fieldnames or [])
            for row in reader:
                entry = VocabEntry(
                    item_no=int(row[field_map["item_no"]].strip()),
                    word=row[field_map["word"]].strip(),
                    meaning_ko=row[field_map["meaning_ko"]].strip(),
                    synonym=_normalize_optional(row[field_map["synonym"]]),
                    antonym=_normalize_optional(row[field_map["antonym"]]),
                    example_en=_normalize_optional(row[field_map["example_en"]]),
                    example_ko=_normalize_optional(row[field_map["example_ko"]]),
                    source_file=path.name,
                )
                if entry.item_no in seen_item_numbers:
                    raise ValueError(
                        f"Duplicate item number {entry.item_no} found in "
                        f"{path.name} and {seen_item_numbers[entry.item_no]}"
                    )
                seen_item_numbers[entry.item_no] = path.name
                entries.append(entry)

    entries.sort(key=lambda entry: entry.item_no)
    return entries


def detect_missing_item_numbers(
    entries: List[VocabEntry],
    expected_start: Optional[int] = None,
    expected_end: Optional[int] = None,
) -> List[int]:
    if not entries:
        return []

    actual_numbers = {entry.item_no for entry in entries}
    start = min(actual_numbers) if expected_start is None else expected_start
    end = max(actual_numbers) if expected_end is None else expected_end
    return [item_no for item_no in range(start, end + 1) if item_no not in actual_numbers]


def _resolve_field_map(path: Path, fieldnames: List[str]) -> Dict[str, str]:
    resolved: Dict[str, str] = {}
    missing: List[str] = []
    for logical_name, aliases in FIELD_ALIASES.items():
        matched = next((alias for alias in aliases if alias in fieldnames), None)
        if matched is None:
            missing.append(f"{logical_name} ({', '.join(aliases)})")
            continue
        resolved[logical_name] = matched
    if missing:
        joined = ", ".join(missing)
        raise ValueError(f"Missing required columns in {path.name}: {joined}")
    return resolved


def _normalize_optional(value: str) -> str:
    stripped = value.strip()
    return "" if stripped == "N/A" else stripped
