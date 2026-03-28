from __future__ import annotations

from typing import Dict, List, Optional

from .builders.exams.standard import (
    QUESTION_TYPES,
    build_standard_exam_paper,
    summarize_answers,
)
from .models import ExamDocument, VocabEntry


def build_exam(
    entries: List[VocabEntry],
    title: str,
    count: int = 30,
    seed: int = 7,
    question_type_counts: Optional[Dict[str, int]] = None,
) -> ExamDocument:
    return build_standard_exam_paper(
        entries,
        title=title,
        count=count,
        seed=seed,
        question_type_counts=question_type_counts,
    )
