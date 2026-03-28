from __future__ import annotations

from dataclasses import dataclass

from ...domain.exam import ExamDocument


@dataclass
class ExamPaper(ExamDocument):
    pass


@dataclass
class AnswerKey(ExamDocument):
    pass

__all__ = ["AnswerKey", "ExamPaper"]
