from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ...html_renderer import write_answer_html, write_exam_html
from ...relations_exam_generator import build_antonym_exam, build_mixed_relations_exam, build_synonym_exam
from ...vocab_load import load_normalized_vocab_csv


def run(args: Namespace) -> int:
    return run_with_paths(
        args.input,
        args.output_dir,
        title=args.title,
        synonym_count=args.synonym_count,
        antonym_count=args.antonym_count,
        mixed_count=args.mixed_count,
    )


def run_with_paths(
    input_path: Path,
    output_dir: Path,
    *,
    title: str,
    synonym_count: int,
    antonym_count: int,
    mixed_count: int,
) -> int:
    entries = load_normalized_vocab_csv(input_path)
    synonym_exam = build_synonym_exam(entries, title=f"{title} 동의어 시험", count=synonym_count)
    antonym_exam = build_antonym_exam(entries, title=f"{title} 반의어 시험", count=antonym_count)
    mixed_exam = build_mixed_relations_exam(entries, title=f"{title} 관계어 혼합 시험", count=mixed_count)

    output_dir.mkdir(parents=True, exist_ok=True)
    write_exam_html(synonym_exam, output_dir / "synonym_test.html")
    write_answer_html(synonym_exam, output_dir / "synonym_answers.html")
    write_exam_html(antonym_exam, output_dir / "antonym_test.html")
    write_answer_html(antonym_exam, output_dir / "antonym_answers.html")
    write_exam_html(mixed_exam, output_dir / "mixed_relations_test.html")
    write_answer_html(mixed_exam, output_dir / "mixed_relations_answers.html")
    return 0

