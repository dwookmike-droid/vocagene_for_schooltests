from __future__ import annotations

from .exam_paper import _inline_markdown_value

from ...domain.exam import ExamDocument


def render_answer_key_markdown(document: ExamDocument, *, variant: str | None = None) -> str:
    rows = [f"{_render_answer_row(question.question_no, question.prompt, question.answer)}" for question in document.questions]
    lines = [
        f"# {_inline_markdown_value(document.title)} 정답지",
        "",
        "- document_kind: answer_key",
        f"- variant: {_inline_markdown_value(variant or 'answer_sheet')}",
        f"- total_answers: {document.total_count}",
        "",
        "## Answers",
        "",
        *rows,
    ]
    return "\n".join(lines).rstrip() + "\n"


def _render_answer_row(question_no: int, prompt: str, answer: str) -> str:
    return "\n".join(
        [
            f"### {question_no}",
            f"- prompt: {_inline_markdown_value(prompt)}",
            f"- answer: {_inline_markdown_value(answer)}",
        ]
    )


__all__ = ["_render_answer_row", "render_answer_key_markdown"]
