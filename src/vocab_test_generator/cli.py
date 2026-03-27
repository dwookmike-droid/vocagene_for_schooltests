from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys
from typing import List, Optional

from .csv_ingest import detect_missing_item_numbers, load_vocab_entries_from_csv_dir
from .exam_generator import build_exam
from .html_renderer import write_answer_html, write_exam_html
from .parser import parse_raw_text_to_review_rows
from .relations_exam_generator import build_antonym_exam, build_mixed_relations_exam, build_synonym_exam
from .vocab_load import load_normalized_vocab_csv
from .writing_renderer import write_writing_sheet_set


CSV_HEADER = [
    "source_title",
    "section_label",
    "item_no",
    "word",
    "meaning_ko",
    "parse_status",
    "issue_code",
    "raw_line",
]

VOCAB_HEADER = [
    "item_no",
    "word",
    "meaning_ko",
    "synonym",
    "antonym",
    "example_en",
    "example_ko",
    "source_file",
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vocab-review",
        description="Convert raw vocab source text into review-ready CSV.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    raw_to_review = subparsers.add_parser(
        "raw-to-review",
        help="Parse raw text and export review CSV.",
    )
    raw_to_review.add_argument("input", type=Path, help="Path to raw text input file.")
    raw_to_review.add_argument("output", type=Path, help="Path to CSV output file.")

    csv_to_vocab = subparsers.add_parser(
        "csv-dir-to-vocab",
        help="Merge structured CSV files into normalized vocab CSV.",
    )
    csv_to_vocab.add_argument("input_dir", type=Path, help="Directory containing source CSV files.")
    csv_to_vocab.add_argument("output", type=Path, help="Path to normalized CSV output file.")
    csv_to_vocab.add_argument(
        "--expected-start",
        type=int,
        default=None,
        help="Expected first item number for gap validation.",
    )
    csv_to_vocab.add_argument(
        "--expected-end",
        type=int,
        default=None,
        help="Expected last item number for gap validation.",
    )
    csv_to_vocab.add_argument(
        "--fail-on-gap",
        action="store_true",
        help="Exit with an error if missing item numbers are detected.",
    )

    vocab_to_html = subparsers.add_parser(
        "vocab-to-html",
        help="Generate printable exam HTML from normalized vocab CSV.",
    )
    vocab_to_html.add_argument("input", type=Path, help="Path to normalized vocab CSV.")
    vocab_to_html.add_argument("output_dir", type=Path, help="Directory for generated HTML files.")
    vocab_to_html.add_argument("--title", default="영어 내신 단어시험", help="Exam title.")
    vocab_to_html.add_argument("--count", type=int, default=None, help="Total number of questions to generate.")
    vocab_to_html.add_argument("--seed", type=int, default=7, help="Random seed for deterministic output.")
    vocab_to_html.add_argument("--word-to-meaning", type=int, default=None, help="Question count for English -> Korean.")
    vocab_to_html.add_argument("--meaning-to-word", type=int, default=None, help="Question count for Korean -> English.")
    vocab_to_html.add_argument("--multiple-choice", type=int, default=None, help="Question count for multiple choice.")

    vocab_to_writing = subparsers.add_parser(
        "vocab-to-writing-html",
        help="Generate writing worksheet HTML files from normalized vocab CSV.",
    )
    vocab_to_writing.add_argument("input", type=Path, help="Path to normalized vocab CSV.")
    vocab_to_writing.add_argument("output_dir", type=Path, help="Directory for generated HTML files.")
    vocab_to_writing.add_argument("--title", default="영어 내신 단어시험", help="Worksheet title.")

    vocab_to_relations = subparsers.add_parser(
        "vocab-to-relations-html",
        help="Generate synonym, antonym, and mixed relation exam HTML files.",
    )
    vocab_to_relations.add_argument("input", type=Path, help="Path to normalized vocab CSV.")
    vocab_to_relations.add_argument("output_dir", type=Path, help="Directory for generated HTML files.")
    vocab_to_relations.add_argument("--title", default="영어 내신 단어시험", help="Exam title.")
    vocab_to_relations.add_argument("--synonym-count", type=int, default=30, help="Question count for synonym exam.")
    vocab_to_relations.add_argument("--antonym-count", type=int, default=30, help="Question count for antonym exam.")
    vocab_to_relations.add_argument("--mixed-count", type=int, default=30, help="Question count for mixed relations exam.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "raw-to-review":
        return _run_raw_to_review(args.input, args.output)
    if args.command == "csv-dir-to-vocab":
        return _run_csv_dir_to_vocab(
            args.input_dir,
            args.output,
            expected_start=args.expected_start,
            expected_end=args.expected_end,
            fail_on_gap=args.fail_on_gap,
        )
    if args.command == "vocab-to-html":
        return _run_vocab_to_html(
            args.input,
            args.output_dir,
            title=args.title,
            count=args.count,
            seed=args.seed,
            word_to_meaning=args.word_to_meaning,
            meaning_to_word=args.meaning_to_word,
            multiple_choice=args.multiple_choice,
        )
    if args.command == "vocab-to-writing-html":
        return _run_vocab_to_writing_html(args.input, args.output_dir, title=args.title)
    if args.command == "vocab-to-relations-html":
        return _run_vocab_to_relations_html(
            args.input,
            args.output_dir,
            title=args.title,
            synonym_count=args.synonym_count,
            antonym_count=args.antonym_count,
            mixed_count=args.mixed_count,
        )

    parser.error(f"Unsupported command: {args.command}")
    return 2


def _run_raw_to_review(input_path: Path, output_path: Path) -> int:
    rows = parse_raw_text_to_review_rows(input_path.read_text(encoding="utf-8"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CSV_HEADER)
        for row in rows:
            writer.writerow(row.as_csv_row())
    return 0


def _run_csv_dir_to_vocab(
    input_dir: Path,
    output_path: Path,
    expected_start: Optional[int] = None,
    expected_end: Optional[int] = None,
    fail_on_gap: bool = False,
) -> int:
    entries = load_vocab_entries_from_csv_dir(input_dir)
    missing_numbers = detect_missing_item_numbers(entries, expected_start, expected_end)
    if missing_numbers:
        warning = _format_gap_warning(missing_numbers)
        print(f"Warning: missing item numbers detected: {warning}", file=sys.stderr)
        if fail_on_gap:
            return 1
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(VOCAB_HEADER)
        for entry in entries:
            writer.writerow(entry.as_csv_row())
    return 0


def _format_gap_warning(missing_numbers: List[int]) -> str:
    ranges = []
    start = missing_numbers[0]
    end = missing_numbers[0]
    for item_no in missing_numbers[1:]:
        if item_no == end + 1:
            end = item_no
            continue
        ranges.append(_format_range(start, end))
        start = end = item_no
    ranges.append(_format_range(start, end))
    return ", ".join(ranges)


def _format_range(start: int, end: int) -> str:
    if start == end:
        return str(start)
    return f"{start}-{end}"


def _run_vocab_to_html(
    input_path: Path,
    output_dir: Path,
    title: str,
    count: Optional[int],
    seed: int,
    word_to_meaning: Optional[int],
    meaning_to_word: Optional[int],
    multiple_choice: Optional[int],
) -> int:
    entries = load_normalized_vocab_csv(input_path)
    question_type_counts = None
    if any(value is not None for value in [word_to_meaning, meaning_to_word, multiple_choice]):
        question_type_counts = {
            "word_to_meaning": word_to_meaning or 0,
            "meaning_to_word": meaning_to_word or 0,
            "multiple_choice": multiple_choice or 0,
        }
        derived_count = sum(question_type_counts.values())
        if count is not None and count != derived_count:
            raise ValueError("`count` must match the sum of the per-type question counts.")
        count = derived_count

    resolved_count = 30 if count is None else count
    document = build_exam(
        entries,
        title=title,
        count=resolved_count,
        seed=seed,
        question_type_counts=question_type_counts,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    write_exam_html(document, output_dir / "student_test.html")
    write_answer_html(document, output_dir / "answer_sheet.html")
    return 0


def _run_vocab_to_writing_html(
    input_path: Path,
    output_dir: Path,
    title: str,
) -> int:
    entries = load_normalized_vocab_csv(input_path)
    write_writing_sheet_set(entries, title=title, output_dir=output_dir)
    return 0


def _run_vocab_to_relations_html(
    input_path: Path,
    output_dir: Path,
    title: str,
    synonym_count: int,
    antonym_count: int,
    mixed_count: int,
) -> int:
    entries = load_normalized_vocab_csv(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    synonym_exam = build_synonym_exam(entries, title=f"{title} 동의어 시험", count=synonym_count)
    antonym_exam = build_antonym_exam(entries, title=f"{title} 반의어 시험", count=antonym_count)
    mixed_exam = build_mixed_relations_exam(entries, title=f"{title} 관계어 혼합 시험", count=mixed_count)

    write_exam_html(synonym_exam, output_dir / "synonym_test.html")
    write_answer_html(synonym_exam, output_dir / "synonym_answers.html")
    write_exam_html(antonym_exam, output_dir / "antonym_test.html")
    write_answer_html(antonym_exam, output_dir / "antonym_answers.html")
    write_exam_html(mixed_exam, output_dir / "mixed_relations_test.html")
    write_answer_html(mixed_exam, output_dir / "mixed_relations_answers.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
