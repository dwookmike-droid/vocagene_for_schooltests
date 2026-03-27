from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class WritingSheetDocument:
    output_name: str
    title: str
    subtitle: str
    prompt_label: str
    answer_label: str
    show_faint_answer: bool


@dataclass
class WritingSheetSet:
    title: str
    documents: List[WritingSheetDocument]
