from __future__ import annotations

from typing import List

from ...models import VocabEntry, WritingSheetDocument, WritingSheetSet


def build_writing_sheet_set(entries: List[VocabEntry], title: str) -> WritingSheetSet:
    del entries

    documents = [
        WritingSheetDocument(
            output_name="korean_writing_practice.html",
            title=title,
            subtitle="한글쓰기 연습버전",
            prompt_label="영어",
            answer_label="한글",
            show_faint_answer=True,
        ),
        WritingSheetDocument(
            output_name="english_writing_practice.html",
            title=title,
            subtitle="영어쓰기 연습버전",
            prompt_label="한글",
            answer_label="영어",
            show_faint_answer=True,
        ),
        WritingSheetDocument(
            output_name="korean_writing_test.html",
            title=title,
            subtitle="한글쓰기 실전버전",
            prompt_label="영어",
            answer_label="한글",
            show_faint_answer=False,
        ),
        WritingSheetDocument(
            output_name="english_writing_test.html",
            title=title,
            subtitle="영어쓰기 실전버전",
            prompt_label="한글",
            answer_label="영어",
            show_faint_answer=False,
        ),
    ]
    return WritingSheetSet(title=title, documents=documents)


__all__ = ["build_writing_sheet_set"]
