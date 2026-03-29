from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ...builders.exams import build_answer_key
from ...builders.exams.relations import (
    build_antonym_exam_paper,
    build_mixed_relations_exam_paper,
    build_synonym_exam_paper,
)
from ...render import RenderedArtifact, write_artifact_bundle
from ...render.export import write_legacy_html_bundle
from ...render.html.answer_key import render_answer_key_html
from ...render.html.exam_paper import render_exam_paper_html
from ...render.markdown.answer_key import render_answer_key_markdown
from ...render.markdown.exam_paper import render_exam_paper_markdown
from ...vocab_load import load_normalized_vocab_csv


def run(args: Namespace) -> int:
    return run_with_paths(
        args.input,
        args.output_dir,
        title=args.title,
        synonym_count=args.synonym_count,
        antonym_count=args.antonym_count,
        mixed_count=args.mixed_count,
        include_markdown=True,
    )


def run_legacy(args: Namespace) -> int:
    return run_with_paths(
        args.input,
        args.output_dir,
        title=args.title,
        synonym_count=args.synonym_count,
        antonym_count=args.antonym_count,
        mixed_count=args.mixed_count,
        include_markdown=False,
    )


def run_with_paths(
    input_path: Path,
    output_dir: Path,
    *,
    title: str,
    synonym_count: int,
    antonym_count: int,
    mixed_count: int,
    include_markdown: bool = True,
) -> int:
    entries = load_normalized_vocab_csv(input_path)
    synonym_exam = build_synonym_exam_paper(entries, title=f"{title} 동의어 시험", count=synonym_count)
    antonym_exam = build_antonym_exam_paper(entries, title=f"{title} 반의어 시험", count=antonym_count)
    mixed_exam = build_mixed_relations_exam_paper(entries, title=f"{title} 관계어 혼합 시험", count=mixed_count)
    synonym_answers = build_answer_key(synonym_exam)
    antonym_answers = build_answer_key(antonym_exam)
    mixed_answers = build_answer_key(mixed_exam)

    synonym_html = render_exam_paper_html(synonym_exam)
    synonym_answer_html = render_answer_key_html(synonym_answers)
    antonym_html = render_exam_paper_html(antonym_exam)
    antonym_answer_html = render_answer_key_html(antonym_answers)
    mixed_html = render_exam_paper_html(mixed_exam)
    mixed_answer_html = render_answer_key_html(mixed_answers)

    if include_markdown:
        rendered_outputs = [
            RenderedArtifact(
                basename="synonym_test",
                kind="exam_paper",
                html=synonym_html,
                markdown=render_exam_paper_markdown(synonym_exam, variant="synonym_test"),
            ),
            RenderedArtifact(
                basename="synonym_answers",
                kind="answer_key",
                html=synonym_answer_html,
                markdown=render_answer_key_markdown(synonym_answers, variant="synonym_answers"),
            ),
            RenderedArtifact(
                basename="antonym_test",
                kind="exam_paper",
                html=antonym_html,
                markdown=render_exam_paper_markdown(antonym_exam, variant="antonym_test"),
            ),
            RenderedArtifact(
                basename="antonym_answers",
                kind="answer_key",
                html=antonym_answer_html,
                markdown=render_answer_key_markdown(antonym_answers, variant="antonym_answers"),
            ),
            RenderedArtifact(
                basename="mixed_relations_test",
                kind="exam_paper",
                html=mixed_html,
                markdown=render_exam_paper_markdown(mixed_exam, variant="mixed_relations_test"),
            ),
            RenderedArtifact(
                basename="mixed_relations_answers",
                kind="answer_key",
                html=mixed_answer_html,
                markdown=render_answer_key_markdown(mixed_answers, variant="mixed_relations_answers"),
            ),
        ]
        write_artifact_bundle(output_dir, rendered_outputs)
    else:
        write_legacy_html_bundle(
            output_dir,
            [
                ("synonym_test.html", synonym_html),
                ("synonym_answers.html", synonym_answer_html),
                ("antonym_test.html", antonym_html),
                ("antonym_answers.html", antonym_answer_html),
                ("mixed_relations_test.html", mixed_html),
                ("mixed_relations_answers.html", mixed_answer_html),
            ],
        )
    return 0
