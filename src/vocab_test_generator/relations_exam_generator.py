from __future__ import annotations

from typing import List

from .builders.exams.relations import (
    build_antonym_exam_paper,
    build_mixed_relations_exam_paper,
    build_synonym_exam_paper,
)
from .models import ExamDocument, VocabEntry


def build_synonym_exam(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 11) -> ExamDocument:
    return build_synonym_exam_paper(entries, title=title, count=count, seed=seed)


def build_antonym_exam(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 13) -> ExamDocument:
    return build_antonym_exam_paper(entries, title=title, count=count, seed=seed)


def build_mixed_relations_exam(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 17) -> ExamDocument:
    return build_mixed_relations_exam_paper(entries, title=title, count=count, seed=seed)
