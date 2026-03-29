from __future__ import annotations

import csv
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from ..application.commands.build_relations_exam import run_with_paths as build_relations
from ..application.commands.build_writing_set import run_with_paths as build_writing
from ..application.options import VOCAB_CSV_HEADER
from ..domain.vocab import VocabEntry
from .midterm_manifest import FR_VALIDATION_SENTINELS, MidtermManifest, PassageTarget
from .source_adapters import map_olympos_words_to_entries, map_ybm_csv_rows_to_entries


@dataclass(frozen=True)
class DeliveryResult:
    root_dir: Path


def validate_ybm_lesson1_sources(target: PassageTarget) -> None:
    rows = _read_csv_rows(Path(_require_path(target.structure_csv, field_name="structure_csv", slug=target.slug)))
    item_numbers = {row.get("item_no", "").strip() for row in rows}
    if item_numbers != {"01"}:
        raise ValueError("YBM lesson 1 validation requires only item_no=01 rows.")


def validate_ybm_lesson3_sources(target: PassageTarget) -> None:
    rows = _read_csv_rows(Path(_require_path(target.structure_csv, field_name="structure_csv", slug=target.slug)))
    item_numbers = {row.get("item_no", "").strip() for row in rows}
    if not {"01", "FR"}.issubset(item_numbers):
        raise ValueError("YBM lesson 3 validation requires item_no=01 and item_no=FR rows.")
    _reject_fr_sentinel_words(Path(target.vocab_csv), FR_VALIDATION_SENTINELS)


def validate_olympos_target(target: PassageTarget) -> None:
    item_json_path = Path(_require_path(target.item_json, field_name="item_json", slug=target.slug))
    expected_name = f"{target.source_unit}_{target.item_no}.json"
    if item_json_path.name != expected_name:
        raise ValueError(f"OlympOS target {target.slug!r} requires item_json named {expected_name}.")

    bundle_path = Path(_require_path(target.range_bundle_json, field_name="range_bundle_json", slug=target.slug))
    bundle_rows = _read_json_list(bundle_path)
    expected_bundle_unit = _olympos_bundle_unit_label(target.source_unit or "")
    expected_item_number = str(int(target.item_no))
    if not any(
        row.get("source_unit") == expected_bundle_unit and str(row.get("item_no")) == expected_item_number
        for row in bundle_rows
    ):
        raise ValueError(
            f"OlympOS range bundle {bundle_path.name} does not include {expected_bundle_unit} item_no={expected_item_number}."
        )

    payload = _read_json_dict(item_json_path)
    payload_item_no = str(payload.get("item_no", "")).strip().zfill(2)
    if payload_item_no != target.item_no:
        raise ValueError(
            f"OlympOS item_json {item_json_path.name} does not match approved item_no={target.item_no}."
        )

    expected_title_label = _olympos_expected_title_label(target.source_unit or "", target.item_no)
    # title_short in Lexie raw data is often just the descriptive subtitle
    # without the "Unit X - YY번" identifier, so only validate canonical fields.
    title_fields = {
        "source_title": str(payload.get("source_title", "")).strip(),
        "title": str(payload.get("title", "")).strip(),
    }
    for field_name, candidate in title_fields.items():
        if candidate and expected_title_label not in candidate:
            raise ValueError(
                f"OlympOS item_json {item_json_path.name} has {field_name} drift for {expected_title_label}."
            )


def build_passage_entries(target: PassageTarget) -> list[VocabEntry]:
    if target.provider == "olympos":
        validate_olympos_target(target)
        payload = _read_json_dict(Path(target.item_json or ""))
        words = payload.get("words")
        if isinstance(words, list) and words:
            return map_olympos_words_to_entries(_coerce_mapping_rows(words), slug=target.slug)
        bundle_rows = _selected_olympos_bundle_rows(target)
        return map_olympos_words_to_entries(_olympos_bundle_rows_to_words(bundle_rows), slug=target.slug)

    if target.provider != "ybm":
        raise ValueError(f"Unsupported provider {target.provider!r} for target {target.slug!r}.")

    if target.source_unit == "lesson01":
        validate_ybm_lesson1_sources(target)
    elif target.source_unit == "lesson03":
        validate_ybm_lesson3_sources(target)
    else:
        raise ValueError(f"YBM target {target.slug!r} must use lesson01 or lesson03 source_unit.")

    rows = _read_csv_rows(Path(target.vocab_csv))
    return map_ybm_csv_rows_to_entries(rows, source_file=Path(target.vocab_csv).name)


def build_midterm_passage_pack(manifest: MidtermManifest, output_root: Path) -> DeliveryResult:
    delivery_root = output_root / manifest.delivery_root_name
    staging_root = output_root / f".{manifest.delivery_root_name}.tmp"
    backup_root = output_root / f".{manifest.delivery_root_name}.bak"
    staging_csv_root = staging_root / ".staging"

    if staging_root.exists():
        shutil.rmtree(staging_root)
    if backup_root.exists():
        shutil.rmtree(backup_root)

    try:
        staging_csv_root.mkdir(parents=True, exist_ok=True)
        for target in manifest.targets:
            target_dir = staging_root / target.slug
            normalized_csv = staging_csv_root / f"{target.slug}.csv"
            entries = build_passage_entries(target)
            _write_normalized_vocab_csv(normalized_csv, entries)
            build_writing(
                normalized_csv,
                target_dir / "writing",
                title=target.output_title,
                allow_empty=False,
                include_markdown=True,
            )
            _build_relations_with_fallback(
                normalized_csv,
                target_dir / "relations",
                title=target.output_title,
                relation_counts=_relation_question_counts(entries),
            )
            _write_representatives(target_dir, manifest.representative_targets)

        _write_delivery_root_docs(manifest, staging_root)
        shutil.rmtree(staging_csv_root)

        if delivery_root.exists():
            delivery_root.replace(backup_root)
        try:
            staging_root.replace(delivery_root)
        except Exception:
            if backup_root.exists():
                backup_root.replace(delivery_root)
            raise
        if backup_root.exists():
            shutil.rmtree(backup_root)
        return DeliveryResult(root_dir=delivery_root)
    except Exception:
        if staging_root.exists():
            shutil.rmtree(staging_root)
        if backup_root.exists() and not delivery_root.exists():
            backup_root.replace(delivery_root)
        raise


def _reject_fr_sentinel_words(path: Path, sentinels: Sequence[str]) -> None:
    rows = _read_csv_rows(path)
    words = {row.get("word", "").strip().lower() for row in rows}
    for sentinel in sentinels:
        if sentinel.lower() in words:
            raise ValueError(f"YBM lesson 3 vocab CSV must exclude FR sentinel word {sentinel!r}.")


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise ValueError(f"Required source file not found: {path}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return [{key: (value or "") for key, value in row.items()} for row in reader]


def _read_json_list(path: Path) -> list[Mapping[str, Any]]:
    if not path.exists():
        raise ValueError(f"Required source file not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError(f"Expected JSON list in {path}.")
    return _coerce_mapping_rows(payload)


def _read_json_dict(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ValueError(f"Required source file not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object in {path}.")
    return payload


def _coerce_mapping_rows(rows: list[Any]) -> list[Mapping[str, Any]]:
    result: list[Mapping[str, Any]] = []
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("Expected every row to be a JSON object.")
        result.append(row)
    return result


def _require_path(value: str | None, *, field_name: str, slug: str) -> str:
    if not value:
        raise ValueError(f"Target {slug!r} requires {field_name}.")
    return value


def _olympos_bundle_unit_label(source_unit: str) -> str:
    if not source_unit.startswith("unit"):
        raise ValueError(f"OlympOS source_unit must start with 'unit', got {source_unit!r}.")
    return f"{int(source_unit.removeprefix('unit')):02d}강"


def _olympos_expected_title_label(source_unit: str, item_no: str) -> str:
    if not source_unit.startswith("unit"):
        raise ValueError(f"OlympOS source_unit must start with 'unit', got {source_unit!r}.")
    return f"Unit {int(source_unit.removeprefix('unit'))} - {item_no}번"


def _selected_olympos_bundle_rows(target: PassageTarget) -> list[Mapping[str, Any]]:
    bundle_path = Path(_require_path(target.range_bundle_json, field_name="range_bundle_json", slug=target.slug))
    bundle_rows = _read_json_list(bundle_path)
    expected_bundle_unit = _olympos_bundle_unit_label(target.source_unit or "")
    expected_item_number = str(int(target.item_no))
    return [
        row
        for row in bundle_rows
        if row.get("source_unit") == expected_bundle_unit and str(row.get("item_no")) == expected_item_number
    ]


def _olympos_bundle_rows_to_words(rows: Sequence[Mapping[str, Any]]) -> list[Mapping[str, str]]:
    converted_rows: list[Mapping[str, str]] = []
    for row in rows:
        definition = str(row.get("definition_ko", "") or "").strip()
        converted_rows.append(
            {
                "word": str(row.get("word", "") or "").strip(),
                "context_meaning_ko": definition,
                "base_meaning_ko": definition,
                "synonyms": _stringify_relation_value(row.get("synonyms")),
                "antonyms": _stringify_relation_value(row.get("antonyms")),
                "source_sentence_en": "",
                "source_sentence_ko": "",
            }
        )
    return converted_rows


def _stringify_relation_value(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(str(item).strip() for item in value if str(item).strip())
    return str(value or "").strip()


def _write_normalized_vocab_csv(path: Path, entries: list[VocabEntry]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(VOCAB_CSV_HEADER)
        writer.writerows(entry.as_csv_row() for entry in entries)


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
    *,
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
            include_markdown=True,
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
            include_markdown=True,
        )


def _write_representatives(target_dir: Path, mapping: Mapping[str, str]) -> None:
    rep_dir = target_dir / "대표"
    rep_dir.mkdir(parents=True, exist_ok=True)
    for output_name, source_html in mapping.items():
        source_html_path = target_dir / source_html
        source_md_path = source_html_path.with_suffix(".md")
        if not source_html_path.exists() or not source_md_path.exists():
            raise ValueError(f"Representative source artifacts are missing for {target_dir.name}: {source_html}")
        shutil.copy2(source_html_path, rep_dir / f"{output_name}.html")
        shutil.copy2(source_md_path, rep_dir / f"{output_name}.md")


def _write_delivery_root_docs(manifest: MidtermManifest, root_dir: Path) -> None:
    (root_dir / "README.md").write_text(_render_delivery_readme(manifest), encoding="utf-8")
    (root_dir / "시험범위.md").write_text(_render_scope_memo(manifest), encoding="utf-8")


def _render_delivery_readme(manifest: MidtermManifest) -> str:
    external_paths = list(dict.fromkeys(_collect_external_paths(manifest)))
    lines = [
        f"# {manifest.delivery_root_name}",
        "",
        "이 산출물은 Lexie 외부 원천 데이터를 읽어 fail-fast 검증 후 생성한 지문 단위 단어시험 묶음이다.",
        "",
        "## 생성 규칙",
        "- rerun 시 같은 delivery root를 통째로 교체한다.",
        "- 검증 또는 생성 중 하나라도 실패하면 partial output을 남기지 않는다.",
        "- 대표 파일은 symlink가 아니라 copy2로 복사한다.",
        "",
        "## 외부 Lexie 원천 경로",
    ]
    lines.extend(f"- {path}" for path in external_paths)
    return "\n".join(lines) + "\n"


def _render_scope_memo(manifest: MidtermManifest) -> str:
    ybm_targets = [target for target in manifest.targets if target.provider == "ybm"]
    olympos_targets = [target for target in manifest.targets if target.provider == "olympos"]

    lines = [
        "# 시험범위",
        "",
        "## 교과서",
    ]
    for target in ybm_targets:
        if target.slug == "YBM-3과":
            lines.append("- YBM 3과는 FR 제외")
        else:
            lines.append(f"- {target.slug.replace('-', ' ')}")
    lines.extend(["", "## 올림포스"])
    lines.extend(f"- {_format_olympos_scope_line(target)}" for target in olympos_targets)
    return "\n".join(lines) + "\n"


def _collect_external_paths(manifest: MidtermManifest) -> list[str]:
    paths = list(manifest.ybm_structure_csvs.values())
    paths.extend(manifest.ybm_vocab_csvs.values())
    paths.extend(manifest.olympos_range_bundles)
    paths.append(manifest.olympos_item_json_root)
    paths.extend(target.item_json for target in manifest.targets if target.item_json)
    return paths


def _format_olympos_scope_line(target: PassageTarget) -> str:
    if not target.source_unit:
        return target.slug
    return f"올림포스 {int(target.source_unit.removeprefix('unit'))}강 {int(target.item_no)}번 지문"
