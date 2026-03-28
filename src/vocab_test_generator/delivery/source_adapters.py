from __future__ import annotations

import re
from typing import Mapping, Sequence

from ..domain.vocab import VocabEntry


_RELATION_SPLIT_PATTERN = re.compile(r"[,/;\n\r]+")


def map_ybm_csv_rows_to_entries(
    rows: Sequence[Mapping[str, str]],
    source_file: str,
) -> list[VocabEntry]:
    entries: list[VocabEntry] = []
    for item_no, row in enumerate(rows, start=1):
        entries.append(
            VocabEntry(
                item_no=item_no,
                word=row["word"].strip(),
                meaning_ko=row["definition_ko"].strip(),
                synonym=_normalize_relation_field(row["synonyms"]),
                antonym=_normalize_relation_field(row["antonyms"]),
                example_en=row["sentence_text"].strip(),
                example_ko=row["sentence_ko"].strip(),
                source_file=source_file,
            )
        )
    return entries


def map_olympos_words_to_entries(
    words: Sequence[Mapping[str, str]],
    slug: str,
) -> list[VocabEntry]:
    entries: list[VocabEntry] = []
    for item_no, row in enumerate(words, start=1):
        meaning_ko = _first_non_empty(row.get("context_meaning_ko", ""), row.get("base_meaning_ko", ""))
        entries.append(
            VocabEntry(
                item_no=item_no,
                word=row["word"].strip(),
                meaning_ko=meaning_ko,
                synonym=_normalize_relation_field(row["synonyms"]),
                antonym=_normalize_relation_field(row["antonyms"]),
                example_en=row["source_sentence_en"].strip(),
                example_ko=row["source_sentence_ko"].strip(),
                source_file=slug,
            )
        )
    return entries


def _first_non_empty(*values: str) -> str:
    for value in values:
        stripped = value.strip()
        if stripped:
            return stripped
    return ""


def _normalize_relation_field(raw: str) -> str:
    cleaned = raw.strip()
    if not cleaned or cleaned == "N/A":
        return ""

    parts = [part.strip() for part in _RELATION_SPLIT_PATTERN.split(cleaned) if part.strip()]
    return ", ".join(parts)
