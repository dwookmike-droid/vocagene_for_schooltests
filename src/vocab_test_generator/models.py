from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class SectionContext:
    source_title: str
    section_label: str
    section_start: Optional[int]
    section_end: Optional[int]


@dataclass
class ParsedItemLine:
    source_title: str
    section_label: str
    raw_line: str
    raw_item_no: Optional[int]
    word: str
    meaning_ko: str
    issue_code: Optional[str] = None


@dataclass
class ReviewRow:
    source_title: str
    section_label: str
    item_no: Optional[int]
    word: str
    meaning_ko: str
    parse_status: str
    issue_code: str
    raw_line: str

    def as_csv_row(self) -> List[str]:
        return [
            self.source_title,
            self.section_label,
            "" if self.item_no is None else str(self.item_no),
            self.word,
            self.meaning_ko,
            self.parse_status,
            self.issue_code,
            self.raw_line,
        ]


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


@dataclass
class ExamQuestion:
    question_no: int
    question_type: str
    prompt: str
    answer: str
    source_item_no: int
    choices: Optional[List[str]] = None


@dataclass
class ExamDocument:
    title: str
    questions: List[ExamQuestion]
    total_count: int


def _split_relation_values(raw: str) -> List[str]:
    cleaned = raw.strip()
    if not cleaned or cleaned == "N/A":
        return []
    return [part.strip() for part in cleaned.split(",") if part.strip()]
