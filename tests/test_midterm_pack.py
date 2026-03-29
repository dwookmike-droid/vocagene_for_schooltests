from __future__ import annotations

import csv
import json
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.midterm_fixture import create_midterm_fixture
from vocab_test_generator.delivery.midterm_manifest import load_midterm_manifest
from vocab_test_generator.delivery.midterm_pack import (
    build_midterm_passage_pack,
    build_passage_entries,
    validate_olympos_target,
    validate_ybm_lesson1_sources,
    validate_ybm_lesson3_sources,
)

class MidtermPackValidationTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.fixture = create_midterm_fixture(Path(self.temp_dir.name))
        self.manifest = load_midterm_manifest(self.fixture.manifest_path)
        self.targets = {target.slug: target for target in self.manifest.targets}

    def test_validate_ybm_lesson1_sources_requires_item01_rows(self) -> None:
        with TemporaryDirectory() as temp_dir:
            structure_path = Path(temp_dir) / "lesson1_main_text_passage_csv_final_v2.csv"
            self._write_csv(
                structure_path,
                fieldnames=["item_no", "item_title", "text_en"],
                rows=[{"item_no": "02", "item_title": "wrong", "text_en": "text"}],
            )
            target = replace(self.targets["YBM-1과"], structure_csv=str(structure_path))

            with self.assertRaisesRegex(ValueError, "lesson 1.+item_no=01"):
                validate_ybm_lesson1_sources(target)

    def test_validate_ybm_lesson3_sources_requires_item01_and_fr_rows(self) -> None:
        with TemporaryDirectory() as temp_dir:
            structure_path = Path(temp_dir) / "lesson3_passage_csv.csv"
            self._write_csv(
                structure_path,
                fieldnames=["item_no", "item_title", "text_en"],
                rows=[{"item_no": "01", "item_title": "main", "text_en": "text"}],
            )
            target = replace(self.targets["YBM-3과"], structure_csv=str(structure_path))

            with self.assertRaisesRegex(ValueError, "item_no=01.+item_no=FR"):
                validate_ybm_lesson3_sources(target)

    def test_validate_ybm_lesson3_sources_rejects_fr_sentinel_words_in_vocab_csv(self) -> None:
        with TemporaryDirectory() as temp_dir:
            vocab_path = Path(temp_dir) / "동대전고2_YBM박영어I_3과_기본어휘.csv"
            self._write_csv(
                vocab_path,
                fieldnames=[
                    "word",
                    "definition_ko",
                    "synonyms",
                    "antonyms",
                    "sentence_text",
                    "sentence_ko",
                ],
                rows=[
                    {
                        "word": "sweet spot",
                        "definition_ko": "핵심 지점",
                        "synonyms": "",
                        "antonyms": "",
                        "sentence_text": "A sample sentence.",
                        "sentence_ko": "예문",
                    }
                ],
            )
            target = replace(self.targets["YBM-3과"], vocab_csv=str(vocab_path))

            with self.assertRaisesRegex(ValueError, "sweet spot"):
                validate_ybm_lesson3_sources(target)

    def test_validate_olympos_target_requires_matching_unit_item_json(self) -> None:
        target = replace(
            self.targets["올림포스-unit11-05"],
            item_json="/tmp/unit11_99.json",
            vocab_csv="/tmp/unit11_99.json",
        )

        with self.assertRaisesRegex(ValueError, "unit11_05"):
            validate_olympos_target(target)

    def test_validate_olympos_target_requires_selected_item_in_extracted_range_bundle(self) -> None:
        source_target = self.targets["올림포스-unit11-05"]
        with TemporaryDirectory() as temp_dir:
            bundle_path = Path(temp_dir) / "extracted_09_11.json"
            rows = json.loads(Path(source_target.range_bundle_json or "").read_text(encoding="utf-8"))
            filtered_rows = [
                row
                for row in rows
                if not (row.get("source_unit") == "11강" and str(row.get("item_no")) == "5")
            ]
            bundle_path.write_text(json.dumps(filtered_rows, ensure_ascii=False, indent=2), encoding="utf-8")
            target = replace(source_target, range_bundle_json=str(bundle_path))

            with self.assertRaisesRegex(ValueError, "extracted_09_11.json"):
                validate_olympos_target(target)

    def test_validate_olympos_target_rejects_title_drift_from_item_json(self) -> None:
        source_target = self.targets["올림포스-unit11-05"]
        with TemporaryDirectory() as temp_dir:
            item_path = Path(temp_dir) / "unit11_05.json"
            payload = json.loads(Path(source_target.item_json or "").read_text(encoding="utf-8"))
            payload["source_title"] = "Unit 9 - 05번: wrong title"
            item_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            target = replace(
                source_target,
                item_json=str(item_path),
                vocab_csv=str(item_path),
            )

            with self.assertRaisesRegex(ValueError, "source_title"):
                validate_olympos_target(target)

    def test_validate_olympos_target_allows_title_short_without_unit_label(self) -> None:
        source_target = self.targets["올림포스-unit11-05"]
        with TemporaryDirectory() as temp_dir:
            item_path = Path(temp_dir) / "unit11_05.json"
            payload = json.loads(Path(source_target.item_json or "").read_text(encoding="utf-8"))
            payload["title_short"] = "아기의 선천적인 미소 능력과 이를 유지시키는 사회적 피드백"
            item_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            target = replace(
                source_target,
                item_json=str(item_path),
                vocab_csv=str(item_path),
            )

            validate_olympos_target(target)

    def test_build_passage_entries_maps_ybm_source_csv_rows(self) -> None:
        target = self.targets["YBM-1과"]

        entries = build_passage_entries(target)

        self.assertGreater(len(entries), 0)
        self.assertEqual(entries[0].item_no, 1)
        self.assertEqual(entries[0].source_file, Path(target.vocab_csv).name)

    def test_build_passage_entries_maps_olympos_item_json_words(self) -> None:
        target = self.targets["올림포스-unit11-05"]

        entries = build_passage_entries(target)

        self.assertGreater(len(entries), 0)
        self.assertEqual(entries[0].item_no, 1)
        self.assertEqual(entries[0].source_file, target.slug)

    def test_build_passage_entries_falls_back_to_olympos_bundle_rows_when_words_are_missing(self) -> None:
        target = self.targets["올림포스-unit01-03"]

        entries = build_passage_entries(target)

        self.assertGreater(len(entries), 0)
        self.assertEqual(entries[0].item_no, 1)
        self.assertEqual(entries[0].source_file, target.slug)

    @staticmethod
    def _write_csv(path: Path, *, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

class MidtermPackBuildTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.fixture = create_midterm_fixture(Path(self.temp_dir.name))
        self.manifest = load_midterm_manifest(self.fixture.manifest_path)
        self.targets = {target.slug: target for target in self.manifest.targets}

    def test_build_midterm_passage_pack_writes_writing_and_relations_per_target(self) -> None:
        manifest = replace(
            self.manifest,
            targets=(self.targets["YBM-1과"], self.targets["올림포스-unit01-03"]),
        )

        with TemporaryDirectory() as temp_dir:
            result = build_midterm_passage_pack(manifest, output_root=Path(temp_dir))

            self.assertTrue((result.root_dir / "YBM-1과" / "writing" / "korean_writing_test.html").exists())
            self.assertTrue((result.root_dir / "YBM-1과" / "relations" / "synonym_test.md").exists())
            self.assertTrue((result.root_dir / "올림포스-unit01-03" / "writing" / "english_writing_test.md").exists())
            self.assertFalse(any(result.root_dir.rglob("normalized_vocab.csv")))

    def test_build_midterm_passage_pack_cleans_partial_output_when_later_target_fails(self) -> None:
        bad_target = replace(
            self.targets["올림포스-unit11-05"],
            item_json="/tmp/unit11_99.json",
            vocab_csv="/tmp/unit11_99.json",
        )
        manifest = replace(
            self.manifest,
            targets=(self.targets["YBM-1과"], bad_target),
        )

        with TemporaryDirectory() as temp_dir:
            output_root = Path(temp_dir)
            with self.assertRaises(ValueError):
                build_midterm_passage_pack(manifest, output_root=output_root)
            self.assertFalse((output_root / self.manifest.delivery_root_name).exists())
            self.assertFalse((output_root / f".{self.manifest.delivery_root_name}.tmp").exists())

    def test_build_midterm_passage_pack_can_replace_existing_delivery_root_on_rerun(self) -> None:
        manifest = replace(
            self.manifest,
            targets=(self.targets["YBM-1과"],),
        )

        with TemporaryDirectory() as temp_dir:
            output_root = Path(temp_dir)
            first = build_midterm_passage_pack(manifest, output_root=output_root)
            extra_file = first.root_dir / "obsolete.txt"
            extra_file.write_text("old", encoding="utf-8")

            second = build_midterm_passage_pack(manifest, output_root=output_root)

            self.assertEqual(first.root_dir, second.root_dir)
            self.assertTrue((second.root_dir / "YBM-1과" / "writing" / "korean_writing_test.html").exists())
            self.assertFalse(extra_file.exists())


class MidtermPackArtifactTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.fixture = create_midterm_fixture(Path(self.temp_dir.name))
        self.manifest = load_midterm_manifest(self.fixture.manifest_path)
        self.targets = {target.slug: target for target in self.manifest.targets}

    def test_build_midterm_passage_pack_copies_all_representative_files(self) -> None:
        manifest = replace(
            self.manifest,
            targets=(self.targets["YBM-1과"],),
        )

        with TemporaryDirectory() as temp_dir:
            result = build_midterm_passage_pack(manifest, output_root=Path(temp_dir))

            rep_dir = result.root_dir / "YBM-1과" / "대표"
            self.assertTrue((rep_dir / "한글쓰기-실전.html").exists())
            self.assertTrue((rep_dir / "한글쓰기-실전.md").exists())
            self.assertTrue((rep_dir / "영어쓰기-실전.html").exists())
            self.assertTrue((rep_dir / "영어쓰기-실전.md").exists())
            self.assertTrue((rep_dir / "동의어-시험.html").exists())
            self.assertTrue((rep_dir / "동의어-시험.md").exists())
            self.assertTrue((rep_dir / "반의어-시험.html").exists())
            self.assertTrue((rep_dir / "반의어-시험.md").exists())

    def test_build_midterm_passage_pack_writes_root_readme_and_scope_memo(self) -> None:
        manifest = replace(
            self.manifest,
            targets=(self.targets["YBM-3과"], self.targets["올림포스-unit11-05"]),
        )

        with TemporaryDirectory() as temp_dir:
            result = build_midterm_passage_pack(manifest, output_root=Path(temp_dir))

            readme = (result.root_dir / "README.md").read_text(encoding="utf-8")
            scope = (result.root_dir / "시험범위.md").read_text(encoding="utf-8")
            self.assertIn("Lexie", readme)
            self.assertIn("fail-fast", readme)
            self.assertIn("YBM 3과는 FR 제외", scope)
            self.assertIn("올림포스 11강 5번 지문", scope)


if __name__ == "__main__":
    unittest.main()
