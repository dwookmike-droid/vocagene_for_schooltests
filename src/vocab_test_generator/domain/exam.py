from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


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


@dataclass
class ExamPaper(ExamDocument):
    pass


@dataclass
class AnswerKey(ExamDocument):
    pass
