from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ...builders.exams.relations import (
    build_antonym_answer_key,
    build_antonym_exam_paper,
    build_mixed_relations_answer_key,
    build_mixed_relations_exam_paper,
    build_synonym_answer_key,
    build_synonym_exam_paper,
)
from ...render.export import write_html
from ...render.html.answer_key import render_answer_key_html
from ...render.html.exam_paper import render_exam_paper_html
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
    synonym_exam = build_synonym_exam_paper(entries, title=f"{title} 동의어 시험", count=synonym_count)
    antonym_exam = build_antonym_exam_paper(entries, title=f"{title} 반의어 시험", count=antonym_count)
    mixed_exam = build_mixed_relations_exam_paper(entries, title=f"{title} 관계어 혼합 시험", count=mixed_count)
    synonym_answers = build_synonym_answer_key(entries, title=f"{title} 동의어 시험", count=synonym_count)
    antonym_answers = build_antonym_answer_key(entries, title=f"{title} 반의어 시험", count=antonym_count)
    mixed_answers = build_mixed_relations_answer_key(entries, title=f"{title} 관계어 혼합 시험", count=mixed_count)

    rendered_outputs = [
        (output_dir / "synonym_test.html", render_exam_paper_html(synonym_exam)),
        (output_dir / "synonym_answers.html", render_answer_key_html(synonym_answers)),
        (output_dir / "antonym_test.html", render_exam_paper_html(antonym_exam)),
        (output_dir / "antonym_answers.html", render_answer_key_html(antonym_answers)),
        (output_dir / "mixed_relations_test.html", render_exam_paper_html(mixed_exam)),
        (output_dir / "mixed_relations_answers.html", render_answer_key_html(mixed_answers)),
    ]
    for output_path, html in rendered_outputs:
        write_html(html, output_path)
    return 0
