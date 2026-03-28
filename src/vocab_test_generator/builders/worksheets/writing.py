from __future__ import annotations

from typing import List, Literal

from ...domain.vocab import VocabEntry
from ...domain.worksheet import WritingSheetDocument, WritingSheetRow, WritingSheetSet

Direction = Literal["word_to_meaning", "meaning_to_word"]


def build_writing_sheet_set(entries: List[VocabEntry], title: str) -> WritingSheetSet:
    documents = []
    for output_name, subtitle, prompt_label, answer_label, show_faint_answer, direction in _document_specs():
        documents.append(
        WritingSheetDocument(
            output_name=output_name,
            title=title,
            subtitle=subtitle,
            prompt_label=prompt_label,
            answer_label=answer_label,
            show_faint_answer=show_faint_answer,
            rows=_build_rows(entries, direction),
        )
        )
    return WritingSheetSet(title=title, documents=documents)


def _document_specs() -> list[tuple[str, str, str, str, bool, Direction]]:
    return [
        ("korean_writing_practice.html", "한글쓰기 연습버전", "영어", "한글", True, "word_to_meaning"),
        ("english_writing_practice.html", "영어쓰기 연습버전", "한글", "영어", True, "meaning_to_word"),
        ("korean_writing_test.html", "한글쓰기 실전버전", "영어", "한글", False, "word_to_meaning"),
        ("english_writing_test.html", "영어쓰기 실전버전", "한글", "영어", False, "meaning_to_word"),
    ]


def _build_rows(entries: List[VocabEntry], direction: Direction) -> list[WritingSheetRow]:
    return [_build_row(entry, direction) for entry in entries]


def _build_row(entry: VocabEntry, direction: Direction) -> WritingSheetRow:
    if direction == "word_to_meaning":
        prompt = entry.word
        answer = entry.meaning_ko
    elif direction == "meaning_to_word":
        prompt = entry.meaning_ko
        answer = entry.word
    else:
        raise ValueError(f"Unsupported writing sheet direction: {direction!r}")

    return WritingSheetRow(
        item_no=entry.item_no,
        prompt=prompt,
        answer=answer,
        synonym=entry.primary_synonym() or "-",
        antonym=entry.primary_antonym() or "-",
    )


__all__ = ["build_writing_sheet_set"]
