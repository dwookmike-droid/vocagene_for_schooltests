from __future__ import annotations

import re
from typing import List

from ...domain.exam import ExamDocument
from ...models import ExamQuestion


def render_exam_paper_markdown(document: ExamDocument, *, variant: str | None = None) -> str:
    ordered_types = _ordered_types(document.questions)
    sections = [
        _render_section(document.questions, question_type, index + 1)
        for index, question_type in enumerate(ordered_types)
    ]
    lines = [
        f"# {_inline_markdown_value(document.title)} 시험지",
        "",
        "- document_kind: exam_paper",
        f"- variant: {_inline_markdown_value(variant or 'student_test')}",
        f"- total_questions: {document.total_count}",
        "",
        *sections,
    ]
    return "\n".join(lines).rstrip() + "\n"


def _render_section(questions: List[ExamQuestion], question_type: str, section_number: int) -> str:
    section_questions = [question for question in questions if question.question_type == question_type]
    lines = [
        f"## Section {section_number} | {_section_title(question_type)}",
        f"- section_questions: {len(section_questions)}",
        "",
    ]
    for question in section_questions:
        lines.extend(_render_question(question))
        lines.append("")
    return "\n".join(lines).rstrip()


def _render_question(question: ExamQuestion) -> list[str]:
    lines = [
        f"### Question {question.question_no}",
        f"- type: {question.question_type}",
        f"- prompt: {_inline_markdown_value(question.prompt)}",
        "- answer_line: true",
    ]
    if question.choices:
        lines.append("- choices:")
        for label, choice in zip(["A", "B", "C", "D"], question.choices):
            lines.append(f"- choice {label}: {_inline_markdown_value(choice)}")
    return lines


def _ordered_types(questions: List[ExamQuestion]) -> List[str]:
    seen = []
    for question in questions:
        if question.question_type not in seen:
            seen.append(question.question_type)
    return seen


def _section_title(question_type: str) -> str:
    title_map = {
        "word_to_meaning": "영어를 보고 뜻 쓰기",
        "meaning_to_word": "뜻을 보고 영어 쓰기",
        "multiple_choice": "객관식 뜻 고르기",
        "word_to_synonym": "단어를 보고 동의어 쓰기",
        "synonym_to_word": "동의어를 보고 원 단어 쓰기",
        "word_to_antonym": "단어를 보고 반의어 쓰기",
        "antonym_to_word": "반의어를 보고 원 단어 쓰기",
        "synonym_choice": "객관식 동의어 고르기",
        "antonym_choice": "객관식 반의어 고르기",
    }
    return title_map[question_type]


def _inline_markdown_value(value: str) -> str:
    normalized = value.replace("\r\n", "\n").replace("\r", "\n")
    normalized = normalized.replace("\n", "\\n")
    normalized = re.sub(r"\t+", " ", normalized)
    return normalized.strip()


__all__ = ["_inline_markdown_value", "_ordered_types", "_render_question", "_render_section", "render_exam_paper_markdown"]
