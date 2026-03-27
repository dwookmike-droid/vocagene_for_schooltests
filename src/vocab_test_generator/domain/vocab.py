from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class VocabEntry:
    item_no: int
    word: str
    meaning_ko: str
    synonym: str
    antonym: str
    example_en: str
    example_ko: str
    source_file: str

    def as_csv_row(self) -> List[str]:
        return [
            str(self.item_no),
            self.word,
            self.meaning_ko,
            self.synonym,
            self.antonym,
            self.example_en,
            self.example_ko,
            self.source_file,
        ]

    def synonym_candidates(self) -> List[str]:
        return _split_relation_values(self.synonym)

    def antonym_candidates(self) -> List[str]:
        return _split_relation_values(self.antonym)

    def primary_synonym(self) -> str:
        candidates = self.synonym_candidates()
        return candidates[0] if candidates else ""

    def primary_antonym(self) -> str:
        candidates = self.antonym_candidates()
        return candidates[0] if candidates else ""


def _split_relation_values(raw: str) -> List[str]:
    cleaned = raw.strip()
    if not cleaned or cleaned == "N/A":
        return []
    return [part.strip() for part in cleaned.split(",") if part.strip()]
