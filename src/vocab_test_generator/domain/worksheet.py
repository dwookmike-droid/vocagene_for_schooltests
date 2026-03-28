from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class WritingSheetRow:
    item_no: int
    prompt: str
    answer: str
    synonym: str
    antonym: str


@dataclass
class WritingSheetDocument:
    output_name: str
    title: str
    subtitle: str
    prompt_label: str
    answer_label: str
    show_faint_answer: bool
    direction: str = ""
    rows: List[WritingSheetRow] = field(default_factory=list)


@dataclass
class WritingSheetSet:
    title: str
    documents: List[WritingSheetDocument]
