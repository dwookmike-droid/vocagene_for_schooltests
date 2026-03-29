from __future__ import annotations

import argparse
from pathlib import Path

from ..application.commands import (
    build_midterm_passage_pack,
    build_relations_exam,
    build_standard_exam,
    build_writing_set,
    csv_dir_to_vocab,
    raw_to_review,
    watch_input,
)
from ..application.options import DEFAULT_RELATIONS_COUNT, DEFAULT_STANDARD_SEED, DEFAULT_TITLE


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vocab-review",
        description="Convert raw vocab source text into review-ready CSV.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    _build_grouped_parsers(subparsers)
    _configure_watch_parser(
        subparsers.add_parser("watch", help="Watch an input folder and auto-build outputs."),
        watch_input.run,
    )
    _build_legacy_shim_parsers(subparsers)
    return parser


def _build_grouped_parsers(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    ingest = subparsers.add_parser("ingest", help="Preprocess source inputs into review or vocab CSV outputs.")
    ingest_subparsers = ingest.add_subparsers(dest="ingest_command", required=True)

    _configure_raw_to_review_parser(
        ingest_subparsers.add_parser("raw-to-review", help="Parse raw text and export review CSV."),
        raw_to_review.run,
    )
    _configure_csv_dir_to_vocab_parser(
        ingest_subparsers.add_parser("csv-dir-to-vocab", help="Merge structured CSV files into normalized vocab CSV."),
        csv_dir_to_vocab.run,
    )

    build = subparsers.add_parser("build", help="Generate exams and worksheets from normalized vocab CSV.")
    build_subparsers = build.add_subparsers(dest="build_command", required=True)

    exam = build_subparsers.add_parser("exam", help="Generate exam outputs.")
    exam_subparsers = exam.add_subparsers(dest="exam_command", required=True)
    _configure_standard_exam_parser(
        exam_subparsers.add_parser("standard", help="Generate the standard exam HTML set."),
        build_standard_exam.run,
    )
    _configure_relations_exam_parser(
        exam_subparsers.add_parser("relations", help="Generate synonym, antonym, and mixed relation exams."),
        build_relations_exam.run,
    )

    worksheet = build_subparsers.add_parser("worksheet", help="Generate worksheet outputs.")
    worksheet_subparsers = worksheet.add_subparsers(dest="worksheet_command", required=True)
    _configure_writing_parser(
        worksheet_subparsers.add_parser("writing", help="Generate the writing worksheet HTML set."),
        build_writing_set.run,
    )

    delivery = build_subparsers.add_parser("delivery", help="Generate delivery-ready grouped outputs.")
    delivery_subparsers = delivery.add_subparsers(dest="delivery_command", required=True)
    _configure_midterm_delivery_parser(
        delivery_subparsers.add_parser("midterm-passage-pack", help="Generate the approved midterm passage delivery pack."),
        build_midterm_passage_pack.run,
    )


def _build_legacy_shim_parsers(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    _configure_raw_to_review_parser(
        subparsers.add_parser("raw-to-review", help="Parse raw text and export review CSV."),
        raw_to_review.run,
    )
    _configure_csv_dir_to_vocab_parser(
        subparsers.add_parser("csv-dir-to-vocab", help="Merge structured CSV files into normalized vocab CSV."),
        csv_dir_to_vocab.run,
    )
    _configure_standard_exam_parser(
        subparsers.add_parser("vocab-to-html", help="Generate printable exam HTML from normalized vocab CSV."),
        build_standard_exam.run_legacy,
    )
    _configure_relations_exam_parser(
        subparsers.add_parser("vocab-to-relations-html", help="Generate synonym, antonym, and mixed relation exam HTML files."),
        build_relations_exam.run_legacy,
    )
    _configure_writing_parser(
        subparsers.add_parser("vocab-to-writing-html", help="Generate writing worksheet HTML files from normalized vocab CSV."),
        build_writing_set.run_legacy,
    )


def _configure_raw_to_review_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("input", type=Path, help="Path to raw text input file.")
    parser.add_argument("output", type=Path, help="Path to CSV output file.")
    parser.set_defaults(handler=handler)


def _configure_csv_dir_to_vocab_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("input_dir", type=Path, help="Directory containing source CSV files.")
    parser.add_argument("output", type=Path, help="Path to normalized CSV output file.")
    parser.add_argument("--expected-start", type=int, default=None, help="Expected first item number for gap validation.")
    parser.add_argument("--expected-end", type=int, default=None, help="Expected last item number for gap validation.")
    parser.add_argument("--fail-on-gap", action="store_true", help="Exit with an error if missing item numbers are detected.")
    parser.set_defaults(handler=handler)


def _configure_standard_exam_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("input", type=Path, help="Path to normalized vocab CSV.")
    parser.add_argument("output_dir", type=Path, help="Directory for generated HTML files.")
    parser.add_argument("--title", default=DEFAULT_TITLE, help="Exam title.")
    parser.add_argument("--count", type=int, default=None, help="Total number of questions to generate.")
    parser.add_argument("--seed", type=int, default=DEFAULT_STANDARD_SEED, help="Random seed for deterministic output.")
    parser.add_argument("--word-to-meaning", type=int, default=None, help="Question count for English -> Korean.")
    parser.add_argument("--meaning-to-word", type=int, default=None, help="Question count for Korean -> English.")
    parser.add_argument("--multiple-choice", type=int, default=None, help="Question count for multiple choice.")
    parser.set_defaults(handler=handler)


def _configure_relations_exam_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("input", type=Path, help="Path to normalized vocab CSV.")
    parser.add_argument("output_dir", type=Path, help="Directory for generated HTML files.")
    parser.add_argument("--title", default=DEFAULT_TITLE, help="Exam title.")
    parser.add_argument("--synonym-count", type=int, default=DEFAULT_RELATIONS_COUNT, help="Question count for synonym exam.")
    parser.add_argument("--antonym-count", type=int, default=DEFAULT_RELATIONS_COUNT, help="Question count for antonym exam.")
    parser.add_argument("--mixed-count", type=int, default=DEFAULT_RELATIONS_COUNT, help="Question count for mixed relations exam.")
    parser.set_defaults(handler=handler)


def _configure_writing_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("input", type=Path, help="Path to normalized vocab CSV.")
    parser.add_argument("output_dir", type=Path, help="Directory for generated HTML files.")
    parser.add_argument("--title", default=DEFAULT_TITLE, help="Worksheet title.")
    parser.set_defaults(handler=handler)


def _configure_watch_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("input_root", type=Path, nargs="?", default=Path("input"), help="Root directory containing inbox/archive/review_queue/state.")
    parser.add_argument("--output-root", type=Path, default=Path("output"), help="Directory for generated auto output sets.")
    parser.add_argument("--poll-interval", type=float, default=5.0, help="Polling interval in seconds when watch mode stays active.")
    parser.add_argument("--once", action="store_true", help="Process the current inbox once and exit.")
    parser.add_argument("--pdf", dest="enable_pdf", action="store_true", default=True, help="Generate PDFs after HTML output.")
    parser.add_argument("--no-pdf", dest="enable_pdf", action="store_false", help="Skip PDF generation.")
    parser.set_defaults(handler=handler)


def _configure_midterm_delivery_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("--manifest", type=Path, default=build_midterm_passage_pack.DEFAULT_MANIFEST_PATH, help="Path to the approved midterm delivery manifest JSON.")
    parser.add_argument("--output-root", type=Path, default=build_midterm_passage_pack.DEFAULT_DELIVERY_OUTPUT_ROOT, help="Directory that will receive the fixed delivery root.")
    parser.set_defaults(handler=handler)
