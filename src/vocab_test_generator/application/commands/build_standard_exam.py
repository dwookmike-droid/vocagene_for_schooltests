from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ..options import DEFAULT_STANDARD_COUNT
from ...builders.exams import build_answer_key
from ...builders.exams.standard import build_standard_exam_paper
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
        count=args.count,
        seed=args.seed,
        word_to_meaning=args.word_to_meaning,
        meaning_to_word=args.meaning_to_word,
        multiple_choice=args.multiple_choice,
        include_markdown=True,
    )


def run_legacy(args: Namespace) -> int:
    return run_with_paths(
        args.input,
        args.output_dir,
        title=args.title,
        count=args.count,
        seed=args.seed,
        word_to_meaning=args.word_to_meaning,
        meaning_to_word=args.meaning_to_word,
        multiple_choice=args.multiple_choice,
        include_markdown=False,
    )


def run_with_paths(
    input_path: Path,
    output_dir: Path,
    *,
    title: str,
    count: int | None,
    seed: int,
    word_to_meaning: int | None,
    meaning_to_word: int | None,
    multiple_choice: int | None,
    include_markdown: bool = True,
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

    resolved_count = DEFAULT_STANDARD_COUNT if count is None else count
    exam_paper = build_standard_exam_paper(
        entries,
        title=title,
        count=resolved_count,
        seed=seed,
        question_type_counts=question_type_counts,
    )
    answer_key = build_answer_key(exam_paper)
    student_html = render_exam_paper_html(exam_paper)
    answer_html = render_answer_key_html(answer_key)
    if include_markdown:
        write_artifact_bundle(
            output_dir,
            [
                RenderedArtifact(
                    basename="student_test",
                    kind="exam_paper",
                    html=student_html,
                    markdown=render_exam_paper_markdown(exam_paper, variant="student_test"),
                ),
                RenderedArtifact(
                    basename="answer_sheet",
                    kind="answer_key",
                    html=answer_html,
                    markdown=render_answer_key_markdown(answer_key, variant="answer_sheet"),
                ),
            ],
        )
    else:
        write_legacy_html_bundle(
            output_dir,
            [
                ("student_test.html", student_html),
                ("answer_sheet.html", answer_html),
            ],
        )
    return 0
