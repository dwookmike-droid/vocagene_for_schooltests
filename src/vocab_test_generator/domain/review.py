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
