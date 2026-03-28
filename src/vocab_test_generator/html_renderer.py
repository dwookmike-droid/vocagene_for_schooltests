from __future__ import annotations

from pathlib import Path

from .builders.exams import AnswerKey, ExamPaper
from .models import ExamDocument, ExamQuestion
from .render.export import write_html
from .render.html.answer_key import _render_answer_row, render_answer_key_html
from .render.html.exam_paper import (
    _ordered_types,
    _render_question_block,
    _render_section,
    render_exam_paper_html,
)


def write_exam_html(document: ExamPaper, output_path: Path) -> None:
    write_html(render_exam_paper_html(document), output_path)


def write_answer_html(document: AnswerKey, output_path: Path) -> None:
    write_html(render_answer_key_html(document), output_path)


def _render_exam_html(document: ExamDocument) -> str:
    return render_exam_paper_html(document)


def _render_answer_html(document: ExamDocument) -> str:
    return render_answer_key_html(document)
