from __future__ import annotations

from ...domain.exam import AnswerKey, ExamPaper


def build_answer_key(document: ExamPaper) -> AnswerKey:
    return AnswerKey(
        title=document.title,
        questions=document.questions,
        total_count=document.total_count,
    )


__all__ = ["AnswerKey", "ExamPaper", "build_answer_key"]
