from __future__ import annotations

REVIEW_CSV_HEADER = [
    "source_title",
    "section_label",
    "item_no",
    "word",
    "meaning_ko",
    "parse_status",
    "issue_code",
    "raw_line",
]

VOCAB_CSV_HEADER = [
    "item_no",
    "word",
    "meaning_ko",
    "synonym",
    "antonym",
    "example_en",
    "example_ko",
    "source_file",
]

DEFAULT_TITLE = "영어 내신 단어시험"
DEFAULT_STANDARD_SEED = 7
DEFAULT_STANDARD_COUNT = 30
DEFAULT_RELATIONS_COUNT = 30

