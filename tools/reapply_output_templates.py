from __future__ import annotations

import csv
import re
from pathlib import Path

from vocab_test_generator.application.commands.build_relations_exam import run_with_paths as build_relations
from vocab_test_generator.application.commands.build_standard_exam import run_with_paths as build_standard
from vocab_test_generator.application.commands.build_writing_set import run_with_paths as build_writing
from vocab_test_generator.application.options import DEFAULT_STANDARD_SEED


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = PROJECT_ROOT / "output"
BATCH_SUMMARY_PATH = OUTPUT_ROOT / "2026-03-28-lexie-batch" / "batch_summary.csv"
SAMPLE_VOCAB_PATH = PROJECT_ROOT / "data" / "samples" / "vocab" / "ybm_lesson3_vocab_full149.csv"

TITLE_RE = re.compile(r"<title>(.*?) 시험지</title>")


def parse_counts(raw: str) -> tuple[int, int, int]:
    first, second, third = raw.split("/")
    return int(first), int(second), int(third)


def extract_base_title(output_dir: Path) -> str:
    student_html = (output_dir / "standard" / "student_test.html").read_text(encoding="utf-8")
    match = TITLE_RE.search(student_html)
    if not match:
        raise ValueError(f"Could not extract title from {output_dir / 'standard' / 'student_test.html'}")
    return match.group(1)


def rebuild_output_set(
    *,
    input_path: Path,
    output_dir: Path,
    title: str,
    standard_counts: tuple[int, int, int],
    relations_counts: tuple[int, int, int] | None,
) -> None:
    word_to_meaning, meaning_to_word, multiple_choice = standard_counts
    build_standard(
        input_path,
        output_dir / "standard",
        title=title,
        count=sum(standard_counts),
        seed=DEFAULT_STANDARD_SEED,
        word_to_meaning=word_to_meaning,
        meaning_to_word=meaning_to_word,
        multiple_choice=multiple_choice,
    )
    build_writing(
        input_path,
        output_dir / "writing",
        title=title,
        allow_empty=False,
    )
    if relations_counts is None:
        return

    synonym_count, antonym_count, mixed_count = relations_counts
    build_relations(
        input_path,
        output_dir / "relations",
        title=title,
        synonym_count=synonym_count,
        antonym_count=antonym_count,
        mixed_count=mixed_count,
    )


def rebuild_batch_outputs() -> int:
    processed = 0
    with BATCH_SUMMARY_PATH.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            output_dir = Path(row["output_dir"])
            input_path = output_dir / "normalized_vocab.csv"
            title = extract_base_title(output_dir)
            standard_counts = parse_counts(row["standard_counts"])
            relations_counts = None
            if row["relations_status"] == "ok":
                relations_counts = parse_counts(row["relations_counts"])
            rebuild_output_set(
                input_path=input_path,
                output_dir=output_dir,
                title=title,
                standard_counts=standard_counts,
                relations_counts=relations_counts,
            )
            processed += 1
    return processed


def rebuild_standalone_outputs() -> int:
    standalone_specs = [
        {
            "output_dir": OUTPUT_ROOT / "2026-03-28-sample",
            "input_path": SAMPLE_VOCAB_PATH,
            "standard_counts": (10, 10, 10),
            "relations_counts": (30, 30, 30),
        },
        {
            "output_dir": OUTPUT_ROOT / "2026-03-28-lexie-ybm3",
            "input_path": OUTPUT_ROOT / "2026-03-28-lexie-ybm3" / "normalized_vocab.csv",
            "standard_counts": (10, 10, 10),
            "relations_counts": (30, 30, 30),
        },
        {
            "output_dir": OUTPUT_ROOT / "2026-03-28-lexie-olympos-all",
            "input_path": OUTPUT_ROOT / "2026-03-28-lexie-olympos-all" / "normalized_vocab.csv",
            "standard_counts": (10, 10, 10),
            "relations_counts": (30, 30, 30),
        },
    ]

    for spec in standalone_specs:
        output_dir = spec["output_dir"]
        rebuild_output_set(
            input_path=spec["input_path"],
            output_dir=output_dir,
            title=extract_base_title(output_dir),
            standard_counts=spec["standard_counts"],
            relations_counts=spec["relations_counts"],
        )
    return len(standalone_specs)


def main() -> int:
    batch_count = rebuild_batch_outputs()
    standalone_count = rebuild_standalone_outputs()
    print(f"Rebuilt HTML output sets: {batch_count + standalone_count}")
    print(f"Batch sets: {batch_count}")
    print(f"Standalone sets: {standalone_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
