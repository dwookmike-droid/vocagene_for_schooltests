from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time
from typing import Any

from ..application.commands.build_relations_exam import run_with_paths as build_relations
from ..application.commands.build_standard_exam import run_with_paths as build_standard
from ..application.commands.build_writing_set import run_with_paths as build_writing
from ..application.options import DEFAULT_STANDARD_SEED, REVIEW_CSV_HEADER, VOCAB_CSV_HEADER
from ..domain.review import ReviewRow
from ..domain.vocab import VocabEntry
from ..ingest.csv_directory_loader import FIELD_ALIASES, load_vocab_entries_from_csv_file
from ..ingest.normalized_csv_loader import REQUIRED_COLUMNS, load_normalized_vocab_csv
from ..ingest.raw_text_parser import parse_raw_text_to_review_rows


PDF_RENDERER = Path("/Users/mikekangmoltbot/.agents/skills/html-to-pdf/scripts/html-to-pdf.js")
CSV_KIND_NORMALIZED = "normalized_csv"
CSV_KIND_SOURCE = "source_csv"
CSV_KIND_REVIEW = "review_csv"
CSV_KIND_UNKNOWN = "unknown_csv"
AUTO_GROUP_SUFFIX = "-auto"


@dataclass
class AutoProcessResult:
    source_name: str
    status: str
    classification: str
    message: str
    output_group: str | None = None
    output_dir: str | None = None


def process_inbox_once(input_root: Path, output_root: Path, *, enable_pdf: bool = True) -> list[AutoProcessResult]:
    paths = _ensure_input_structure(input_root)
    output_root.mkdir(parents=True, exist_ok=True)
    manifest = _load_manifest(paths["manifest"])
    results: list[AutoProcessResult] = []

    for source_path in sorted(path for path in paths["inbox"].iterdir() if path.is_file()):
        digest = _sha256_file(source_path)
        if any(record["sha256"] == digest for record in manifest["records"]):
            archived_path = _move_to_bucket(source_path, paths["archive"])
            result = AutoProcessResult(
                source_name=source_path.name,
                status="duplicate_skipped",
                classification="duplicate",
                message=f"Skipped duplicate input; archived to {archived_path}",
            )
            _append_manifest_record(manifest, result, digest, source_path.name)
            _append_log(paths["log"], result)
            results.append(result)
            continue

        result = _process_one(source_path, input_root, output_root, paths, enable_pdf=enable_pdf)
        _append_manifest_record(manifest, result, digest, source_path.name)
        _append_log(paths["log"], result)
        results.append(result)

    _write_manifest(paths["manifest"], manifest)
    return results


def run_watch_loop(
    input_root: Path,
    output_root: Path,
    *,
    enable_pdf: bool = True,
    poll_interval: float = 5.0,
    once: bool = False,
) -> list[AutoProcessResult]:
    latest_results: list[AutoProcessResult] = []
    while True:
        latest_results = process_inbox_once(input_root, output_root, enable_pdf=enable_pdf)
        if once:
            return latest_results
        time.sleep(poll_interval)


def _process_one(
    source_path: Path,
    input_root: Path,
    output_root: Path,
    paths: dict[str, Path],
    *,
    enable_pdf: bool,
) -> AutoProcessResult:
    generated_output_dir: Path | None = None
    try:
        classification = _classify_input(source_path)
        if classification in {"txt", "md", "pdf"}:
            text = _load_text_content(source_path, classification)
            review_rows = parse_raw_text_to_review_rows(text)
            if not review_rows or any(row.parse_status != "ok" for row in review_rows):
                queue_dir = _queue_for_review(
                    source_path,
                    paths["review_queue"],
                    reason="Parsed content requires manual review.",
                    review_rows=review_rows,
                )
                return AutoProcessResult(
                    source_name=source_path.name,
                    status="queued_review",
                    classification=classification,
                    message=f"Moved to review queue: {queue_dir}",
                )

            entries = _entries_from_review_rows(review_rows, source_path.name)
            title = _title_from_review_rows(review_rows, source_path)
            output_dir, output_group = _prepare_output_dir(output_root, source_path.stem)
            generated_output_dir = output_dir
            _write_review_csv(output_dir / "review.csv", review_rows)
            _write_normalized_vocab_csv(output_dir / "normalized_vocab.csv", entries)
            _build_output_bundle(entries, title, output_dir, output_root, enable_pdf=enable_pdf)
            archived_path = _move_to_bucket(source_path, paths["archive"])
            return AutoProcessResult(
                source_name=source_path.name,
                status="processed",
                classification=classification,
                message=f"Generated outputs and archived source to {archived_path}",
                output_group=output_group,
                output_dir=str(output_dir),
            )

        if classification == CSV_KIND_NORMALIZED:
            entries = load_normalized_vocab_csv(source_path)
            title = _title_from_path(source_path)
            output_dir, output_group = _prepare_output_dir(output_root, source_path.stem)
            generated_output_dir = output_dir
            shutil.copy2(source_path, output_dir / "normalized_vocab.csv")
            _build_output_bundle(entries, title, output_dir, output_root, enable_pdf=enable_pdf)
            archived_path = _move_to_bucket(source_path, paths["archive"])
            return AutoProcessResult(
                source_name=source_path.name,
                status="processed",
                classification=classification,
                message=f"Generated outputs and archived source to {archived_path}",
                output_group=output_group,
                output_dir=str(output_dir),
            )

        if classification == CSV_KIND_SOURCE:
            entries = load_vocab_entries_from_csv_file(source_path)
            title = _title_from_path(source_path)
            output_dir, output_group = _prepare_output_dir(output_root, source_path.stem)
            generated_output_dir = output_dir
            _write_normalized_vocab_csv(output_dir / "normalized_vocab.csv", entries)
            _build_output_bundle(entries, title, output_dir, output_root, enable_pdf=enable_pdf)
            archived_path = _move_to_bucket(source_path, paths["archive"])
            return AutoProcessResult(
                source_name=source_path.name,
                status="processed",
                classification=classification,
                message=f"Generated outputs and archived source to {archived_path}",
                output_group=output_group,
                output_dir=str(output_dir),
            )

        queue_dir = _queue_for_review(
            source_path,
            paths["review_queue"],
            reason=f"Unsupported or low-confidence CSV structure: {classification}",
        )
        return AutoProcessResult(
            source_name=source_path.name,
            status="queued_review",
            classification=classification,
            message=f"Moved to review queue: {queue_dir}",
        )
    except Exception as error:
        if generated_output_dir is not None:
            _cleanup_generated_output(generated_output_dir, output_root)
        failed_dir = _move_to_bucket(source_path, paths["failed"], as_directory=True)
        (failed_dir / "reason.txt").write_text(str(error), encoding="utf-8")
        return AutoProcessResult(
            source_name=source_path.name,
            status="failed",
            classification="error",
            message=f"Failed to process input: {error}",
        )


def _ensure_input_structure(input_root: Path) -> dict[str, Path]:
    inbox = input_root / "inbox"
    archive = input_root / "archive"
    review_queue = input_root / "review_queue"
    failed = input_root / "failed"
    state = input_root / "state"
    for path in [inbox, archive, review_queue, failed, state]:
        path.mkdir(parents=True, exist_ok=True)
    return {
        "inbox": inbox,
        "archive": archive,
        "review_queue": review_queue,
        "failed": failed,
        "state": state,
        "manifest": state / "manifest.json",
        "log": state / "processing.log",
    }


def _classify_input(source_path: Path) -> str:
    suffix = source_path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return suffix.lstrip(".")
    if suffix == ".pdf":
        return "pdf"
    if suffix != ".csv":
        return "unknown"

    with source_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, [])

    fieldnames = [field.strip() for field in header]
    if all(column in fieldnames for column in REQUIRED_COLUMNS):
        return CSV_KIND_NORMALIZED
    if all(column in fieldnames for column in REVIEW_CSV_HEADER):
        return CSV_KIND_REVIEW
    if _matches_source_csv(fieldnames):
        return CSV_KIND_SOURCE
    return CSV_KIND_UNKNOWN


def _matches_source_csv(fieldnames: list[str]) -> bool:
    return all(any(alias in fieldnames for alias in aliases) for aliases in FIELD_ALIASES.values())


def _load_text_content(source_path: Path, classification: str) -> str:
    if classification in {"txt", "md"}:
        return source_path.read_text(encoding="utf-8")

    if classification == "pdf":
        completed = subprocess.run(
            ["/opt/homebrew/bin/pdftotext", str(source_path), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
        return completed.stdout

    raise ValueError(f"Unsupported text classification: {classification}")


def _entries_from_review_rows(rows: list[ReviewRow], source_name: str) -> list[VocabEntry]:
    return [
        VocabEntry(
            item_no=row.item_no or 0,
            word=row.word,
            meaning_ko=row.meaning_ko,
            synonym="",
            antonym="",
            example_en="",
            example_ko="",
            source_file=source_name,
        )
        for row in rows
        if row.item_no is not None and row.word and row.meaning_ko
    ]


def _title_from_review_rows(rows: list[ReviewRow], source_path: Path) -> str:
    source_title = next((row.source_title for row in rows if row.source_title), "")
    return _finalize_title(source_title or source_path.stem)


def _title_from_path(source_path: Path) -> str:
    return _finalize_title(source_path.stem)


def _finalize_title(raw_title: str) -> str:
    normalized = re.sub(r"[_-]+", " ", raw_title).strip()
    return f"{normalized} 단어시험"


def _prepare_output_dir(output_root: Path, base_stem: str) -> tuple[Path, str]:
    output_group = f"{datetime.now().date().isoformat()}{AUTO_GROUP_SUFFIX}"
    group_dir = output_root / output_group
    slug = _slugify(base_stem)
    output_dir = group_dir / slug
    suffix = 2
    while output_dir.exists():
        output_dir = group_dir / f"{slug}-{suffix}"
        suffix += 1
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir, output_group


def _build_output_bundle(
    entries: list[VocabEntry],
    title: str,
    output_dir: Path,
    output_root: Path,
    *,
    enable_pdf: bool,
) -> None:
    standard_counts = _standard_question_counts(entries)
    build_standard(
        output_dir / "normalized_vocab.csv",
        output_dir / "standard",
        title=title,
        count=sum(standard_counts.values()),
        seed=DEFAULT_STANDARD_SEED,
        word_to_meaning=standard_counts["word_to_meaning"],
        meaning_to_word=standard_counts["meaning_to_word"],
        multiple_choice=standard_counts["multiple_choice"],
    )
    build_writing(output_dir / "normalized_vocab.csv", output_dir / "writing", title=title, allow_empty=False)

    relation_counts = _relation_question_counts(entries)
    if sum(relation_counts.values()) > 0:
        _build_relations_with_fallback(output_dir / "normalized_vocab.csv", output_dir / "relations", title, relation_counts)

    if enable_pdf:
        _render_output_pdfs(output_dir, output_root)


def _standard_question_counts(entries: list[VocabEntry]) -> dict[str, int]:
    total = min(30, len(entries))
    unique_meanings = len({entry.meaning_ko for entry in entries})
    if total <= 0:
        raise ValueError("No vocab entries available after parsing.")
    if unique_meanings < 4 or total < 3:
        word_to_meaning = total // 2 + total % 2
        meaning_to_word = total // 2
        return {
            "word_to_meaning": word_to_meaning,
            "meaning_to_word": meaning_to_word,
            "multiple_choice": 0,
        }

    base, remainder = divmod(total, 3)
    counts = {"word_to_meaning": base, "meaning_to_word": base, "multiple_choice": base}
    if remainder >= 1:
        counts["word_to_meaning"] += 1
    if remainder >= 2:
        counts["meaning_to_word"] += 1
    return counts


def _relation_question_counts(entries: list[VocabEntry]) -> dict[str, int]:
    synonym_count = min(30, sum(1 for entry in entries if entry.primary_synonym()))
    antonym_count = min(30, sum(1 for entry in entries if entry.primary_antonym()))
    relation_count = sum(1 for entry in entries if entry.primary_synonym() or entry.primary_antonym())
    mixed_count = min(30, relation_count) if relation_count >= 4 else 0
    return {
        "synonym_count": synonym_count,
        "antonym_count": antonym_count,
        "mixed_count": mixed_count,
    }


def _build_relations_with_fallback(
    input_path: Path,
    output_dir: Path,
    title: str,
    relation_counts: dict[str, int],
) -> None:
    try:
        build_relations(
            input_path,
            output_dir,
            title=title,
            synonym_count=relation_counts["synonym_count"],
            antonym_count=relation_counts["antonym_count"],
            mixed_count=relation_counts["mixed_count"],
        )
    except ValueError:
        if relation_counts["mixed_count"] <= 0:
            raise
        build_relations(
            input_path,
            output_dir,
            title=title,
            synonym_count=relation_counts["synonym_count"],
            antonym_count=relation_counts["antonym_count"],
            mixed_count=0,
        )


def _render_output_pdfs(output_dir: Path, output_root: Path) -> None:
    if not PDF_RENDERER.exists():
        raise FileNotFoundError(f"PDF renderer not found: {PDF_RENDERER}")

    pdf_root = output_root / "PDFs"
    for html_path in sorted(output_dir.rglob("*.html")):
        relative = html_path.relative_to(output_root).with_suffix(".pdf")
        pdf_path = pdf_root / relative
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["node", str(PDF_RENDERER), str(html_path), str(pdf_path)], check=True)


def _cleanup_generated_output(output_dir: Path, output_root: Path) -> None:
    shutil.rmtree(output_dir, ignore_errors=True)
    current = output_dir.parent
    while current != output_root and current.exists():
        try:
            current.rmdir()
        except OSError:
            break
        current = current.parent


def _write_review_csv(path: Path, rows: list[ReviewRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(REVIEW_CSV_HEADER)
        for row in rows:
            writer.writerow(row.as_csv_row())


def _write_normalized_vocab_csv(path: Path, entries: list[VocabEntry]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(VOCAB_CSV_HEADER)
        for entry in entries:
            writer.writerow(entry.as_csv_row())


def _queue_for_review(
    source_path: Path,
    review_queue_root: Path,
    *,
    reason: str,
    review_rows: list[ReviewRow] | None = None,
) -> Path:
    queue_dir = _reserve_bucket_path(review_queue_root, source_path.stem)
    queue_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source_path), str(queue_dir / source_path.name))
    (queue_dir / "reason.txt").write_text(f"{reason}\nneeds_review", encoding="utf-8")
    if review_rows is not None:
        _write_review_csv(queue_dir / "review.csv", review_rows)
    return queue_dir


def _move_to_bucket(source_path: Path, bucket_root: Path, *, as_directory: bool = False) -> Path:
    if as_directory:
        bucket_path = _reserve_bucket_path(bucket_root, source_path.stem)
        bucket_path.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source_path), str(bucket_path / source_path.name))
        return bucket_path

    bucket_path = _reserve_bucket_path(bucket_root, source_path.stem, source_path.suffix)
    bucket_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source_path), str(bucket_path))
    return bucket_path


def _reserve_bucket_path(root: Path, stem: str, suffix: str = "") -> Path:
    candidate = root / f"{_timestamp_prefix()}-{_slugify(stem)}{suffix}"
    counter = 2
    while candidate.exists():
        candidate = root / f"{_timestamp_prefix()}-{_slugify(stem)}-{counter}{suffix}"
        counter += 1
    return candidate


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^\w가-힣-]+", "-", value.strip(), flags=re.UNICODE)
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-_")
    return cleaned or "input"


def _timestamp_prefix() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_manifest(path: Path) -> dict[str, list[dict[str, Any]]]:
    if not path.exists():
        return {"records": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_manifest(path: Path, manifest: dict[str, list[dict[str, Any]]]) -> None:
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def _append_manifest_record(
    manifest: dict[str, list[dict[str, Any]]],
    result: AutoProcessResult,
    sha256: str,
    source_name: str,
) -> None:
    record = asdict(result)
    record["sha256"] = sha256
    record["processed_at"] = datetime.now().isoformat(timespec="seconds")
    record["source_name"] = source_name
    manifest["records"].append(record)


def _append_log(path: Path, result: AutoProcessResult) -> None:
    log_line = f"{datetime.now().isoformat(timespec='seconds')} | {result.status} | {result.source_name} | {result.message}\n"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(log_line)
