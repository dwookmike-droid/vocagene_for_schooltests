from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path

from vocab_test_generator.delivery.midterm_manifest import DELIVERY_ROOT_NAME


REPRESENTATIVE_TARGETS = {
    "한글쓰기-실전": "writing/korean_writing_test.html",
    "영어쓰기-실전": "writing/english_writing_test.html",
    "동의어-시험": "relations/synonym_test.html",
    "반의어-시험": "relations/antonym_test.html",
}

FR_VALIDATION_SENTINELS = ["seam", "seams", "Magnus", "sweet spot"]


@dataclass(frozen=True)
class MidtermFixture:
    root: Path
    manifest_path: Path


def create_midterm_fixture(root: Path) -> MidtermFixture:
    source_root = root / "lexie"
    ybm_structure_csvs = {
        "1과": str(source_root / "ybm" / "lesson01" / "structure.csv"),
        "3과": str(source_root / "ybm" / "lesson03" / "structure.csv"),
    }
    ybm_vocab_csvs = {
        "1과": str(source_root / "csv" / "ybm_lesson01_vocab.csv"),
        "3과": str(source_root / "csv" / "ybm_lesson03_vocab.csv"),
    }
    olympos_item_json_root = str(source_root / "olympos" / "units")
    olympos_range_bundles = [
        str(source_root / "olympos" / "extracted_01_03.json"),
        str(source_root / "olympos" / "extracted_09_11.json"),
    ]

    _write_csv(
        Path(ybm_structure_csvs["1과"]),
        fieldnames=["item_no", "item_title", "text_en"],
        rows=[
            {"item_no": "01", "item_title": "lesson01", "text_en": "Lesson 1 passage."},
        ],
    )
    _write_csv(
        Path(ybm_structure_csvs["3과"]),
        fieldnames=["item_no", "item_title", "text_en"],
        rows=[
            {"item_no": "01", "item_title": "lesson03-main", "text_en": "Lesson 3 main passage."},
            {"item_no": "FR", "item_title": "lesson03-fr", "text_en": "Lesson 3 FR passage."},
        ],
    )
    _write_csv(
        Path(ybm_vocab_csvs["1과"]),
        fieldnames=["word", "definition_ko", "synonyms", "antonyms", "sentence_text", "sentence_ko"],
        rows=_ybm_vocab_rows("lesson1"),
    )
    _write_csv(
        Path(ybm_vocab_csvs["3과"]),
        fieldnames=["word", "definition_ko", "synonyms", "antonyms", "sentence_text", "sentence_ko"],
        rows=_ybm_vocab_rows("lesson3"),
    )

    unit01_item_path = Path(olympos_item_json_root) / "unit01" / "json" / "items" / "unit01_03.json"
    unit11_item_path = Path(olympos_item_json_root) / "unit11" / "json" / "items" / "unit11_05.json"
    _write_json(
        unit01_item_path,
        {
            "item_no": "03",
            "source_title": "Unit 1 - 03번 sample passage",
            "title": "Unit 1 - 03번 sample passage",
            "title_short": "Unit 1 - 03번",
        },
    )
    _write_json(
        unit11_item_path,
        {
            "item_no": "05",
            "source_title": "Unit 11 - 05번 sample passage",
            "title": "Unit 11 - 05번 sample passage",
            "title_short": "Unit 11 - 05번",
            "words": _olympos_words("unit11-05"),
        },
    )

    _write_json(
        Path(olympos_range_bundles[0]),
        _olympos_bundle_rows(source_unit="01강", item_no=3, label="unit01-03"),
    )
    _write_json(
        Path(olympos_range_bundles[1]),
        _olympos_bundle_rows(source_unit="11강", item_no=5, label="unit11-05"),
    )

    manifest_path = root / "midterm-fixture.json"
    _write_json(
        manifest_path,
        {
            "delivery_root_name": DELIVERY_ROOT_NAME,
            "representative_targets": REPRESENTATIVE_TARGETS,
            "fr_validation_sentinels": FR_VALIDATION_SENTINELS,
            "ybm_structure_csvs": ybm_structure_csvs,
            "ybm_vocab_csvs": ybm_vocab_csvs,
            "olympos_range_bundles": olympos_range_bundles,
            "olympos_item_json_root": olympos_item_json_root,
            "targets": [
                {
                    "slug": "YBM-1과",
                    "provider": "ybm",
                    "vocab_csv": ybm_vocab_csvs["1과"],
                    "structure_csv": ybm_structure_csvs["1과"],
                    "range_bundle_json": None,
                    "item_json": None,
                    "source_unit": "lesson01",
                    "item_no": "01",
                    "output_title": "YBM-1과",
                },
                {
                    "slug": "YBM-3과",
                    "provider": "ybm",
                    "vocab_csv": ybm_vocab_csvs["3과"],
                    "structure_csv": ybm_structure_csvs["3과"],
                    "range_bundle_json": None,
                    "item_json": None,
                    "source_unit": "lesson03",
                    "item_no": "01",
                    "output_title": "YBM-3과",
                },
                {
                    "slug": "올림포스-unit01-03",
                    "provider": "olympos",
                    "vocab_csv": str(unit01_item_path),
                    "structure_csv": None,
                    "range_bundle_json": olympos_range_bundles[0],
                    "item_json": str(unit01_item_path),
                    "source_unit": "unit01",
                    "item_no": "03",
                    "output_title": "올림포스-unit01-03",
                },
                {
                    "slug": "올림포스-unit11-05",
                    "provider": "olympos",
                    "vocab_csv": str(unit11_item_path),
                    "structure_csv": None,
                    "range_bundle_json": olympos_range_bundles[1],
                    "item_json": str(unit11_item_path),
                    "source_unit": "unit11",
                    "item_no": "05",
                    "output_title": "올림포스-unit11-05",
                },
            ],
        },
    )
    return MidtermFixture(root=root, manifest_path=manifest_path)


def _ybm_vocab_rows(label: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for index in range(1, 5):
        rows.append(
            {
                "word": f"{label}-word-{index}",
                "definition_ko": f"{label}-뜻-{index}",
                "synonyms": f"{label}-syn-{index}",
                "antonyms": f"{label}-ant-{index}",
                "sentence_text": f"{label} example sentence {index}.",
                "sentence_ko": f"{label} 예문 {index}",
            }
        )
    return rows


def _olympos_words(label: str) -> list[dict[str, str]]:
    words: list[dict[str, str]] = []
    for index in range(1, 5):
        words.append(
            {
                "word": f"{label}-word-{index}",
                "context_meaning_ko": f"{label}-뜻-{index}",
                "base_meaning_ko": f"{label}-기본뜻-{index}",
                "synonyms": f"{label}-syn-{index}",
                "antonyms": f"{label}-ant-{index}",
                "source_sentence_en": f"{label} source sentence {index}.",
                "source_sentence_ko": f"{label} 원문 예문 {index}",
            }
        )
    return words


def _olympos_bundle_rows(*, source_unit: str, item_no: int, label: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for index in range(1, 5):
        rows.append(
            {
                "source_unit": source_unit,
                "item_no": item_no,
                "word": f"{label}-bundle-word-{index}",
                "definition_ko": f"{label}-bundle-뜻-{index}",
                "synonyms": [f"{label}-bundle-syn-{index}"],
                "antonyms": [f"{label}-bundle-ant-{index}"],
            }
        )
    return rows


def _write_csv(path: Path, *, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
