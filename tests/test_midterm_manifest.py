from __future__ import annotations

import json
import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.midterm_fixture import create_midterm_fixture
from vocab_test_generator.delivery.midterm_manifest import (
    DELIVERY_ROOT_NAME,
    REPRESENTATIVE_TARGETS,
    load_midterm_manifest,
)


class MidtermManifestContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest_path = Path("data/delivery/dongdaejeon_g2_midterm_2026_1.json")

    def test_loaded_manifest_has_approved_root_name(self) -> None:
        manifest = load_midterm_manifest(self.manifest_path)
        self.assertEqual(manifest.delivery_root_name, DELIVERY_ROOT_NAME)

    def test_custom_manifest_path_loads_without_approved_contract_enforcement(self) -> None:
        with TemporaryDirectory() as temp_dir:
            fixture = create_midterm_fixture(Path(temp_dir))

            manifest = load_midterm_manifest(fixture.manifest_path)

        self.assertEqual(manifest.delivery_root_name, DELIVERY_ROOT_NAME)
        self.assertEqual({target.slug for target in manifest.targets}, {"YBM-1과", "YBM-3과", "올림포스-unit01-03", "올림포스-unit11-05"})

    def test_manifest_contract_targets_and_representatives(self) -> None:
        manifest = load_midterm_manifest(self.manifest_path)

        self.assertEqual(len(manifest.targets), 26)
        self.assertEqual(
            {target.slug for target in manifest.targets},
            {
                "YBM-1과",
                "YBM-3과",
                "올림포스-unit01-03",
                "올림포스-unit01-04",
                "올림포스-unit01-05",
                "올림포스-unit03-02",
                "올림포스-unit03-03",
                "올림포스-unit03-04",
                "올림포스-unit03-05",
                "올림포스-unit05-02",
                "올림포스-unit05-04",
                "올림포스-unit05-05",
                "올림포스-unit05-06",
                "올림포스-unit07-01",
                "올림포스-unit07-02",
                "올림포스-unit07-04",
                "올림포스-unit07-05",
                "올림포스-unit07-06",
                "올림포스-unit09-03",
                "올림포스-unit09-04",
                "올림포스-unit09-05",
                "올림포스-unit11-01",
                "올림포스-unit11-02",
                "올림포스-unit11-03",
                "올림포스-unit11-05",
                "올림포스-unit11-06",
            },
        )
        self.assertEqual(set(manifest.representative_targets), set(REPRESENTATIVE_TARGETS))

    def test_missing_representative_mapping_raises_value_error(self) -> None:
        with self._manifest_copy(lambda payload: payload["representative_targets"].pop("반의어-시험")) as path:
            with self.assertRaises(ValueError):
                load_midterm_manifest(path, enforce_contract=True)

    def test_invalid_provider_value_raises_value_error(self) -> None:
        with self._manifest_copy(lambda payload: payload["targets"][0].__setitem__("provider", "invalid")) as path:
            with self.assertRaises(ValueError):
                load_midterm_manifest(path, enforce_contract=True)

    def test_missing_provider_required_fields_raise_value_error(self) -> None:
        cases = [
            lambda payload: payload["targets"][0].__setitem__("structure_csv", None),
            lambda payload: payload["targets"][2].__setitem__("range_bundle_json", None),
            lambda payload: payload["targets"][2].__setitem__("item_json", None),
        ]
        for mutate in cases:
            with self._manifest_copy(mutate) as path:
                with self.assertRaises(ValueError):
                    load_midterm_manifest(path, enforce_contract=True)

    def test_path_mismatch_against_top_level_mappings_raises_value_error(self) -> None:
        cases = [
            lambda payload: payload["targets"][0].__setitem__(
                "vocab_csv",
                "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/data/csv/wrong.csv",
            ),
            lambda payload: payload["targets"][2].__setitem__(
                "range_bundle_json",
                "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_bad.json",
            ),
            lambda payload: payload["targets"][2].__setitem__(
                "item_json",
                "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit01/json/items/unit01_99.json",
            ),
        ]
        for mutate in cases:
            with self._manifest_copy(mutate) as path:
                with self.assertRaises(ValueError):
                    load_midterm_manifest(path, enforce_contract=True)

    def test_slug_remap_to_other_valid_tuple_raises_value_error(self) -> None:
        with self._manifest_copy(self._remap_olympos_slug_to_other_valid_tuple) as path:
            with self.assertRaises(ValueError):
                load_midterm_manifest(path, enforce_contract=True)

    def test_ybm_lesson3_fr_sentinels_are_baked_in(self) -> None:
        manifest = load_midterm_manifest(self.manifest_path)
        self.assertEqual(
            manifest.fr_validation_sentinels,
            ("seam", "seams", "Magnus", "sweet spot"),
        )

    @contextmanager
    def _manifest_copy(self, mutate):
        with TemporaryDirectory() as temp_dir:
            payload = json.loads(self.manifest_path.read_text(encoding="utf-8"))
            mutate(payload)
            temp_path = Path(temp_dir) / "manifest.json"
            temp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            yield temp_path

    @staticmethod
    def _remap_olympos_slug_to_other_valid_tuple(payload: dict[str, object]) -> None:
        targets = payload["targets"]
        assert isinstance(targets, list)
        target = targets[2]
        assert isinstance(target, dict)
        olympos_item_json_root = payload["olympos_item_json_root"]
        olympos_range_bundles = payload["olympos_range_bundles"]
        assert isinstance(olympos_item_json_root, str)
        assert isinstance(olympos_range_bundles, list)
        target.update(
            {
                "source_unit": "unit05",
                "item_no": "02",
                "vocab_csv": f"{olympos_item_json_root}/unit05/json/items/unit05_02.json",
                "range_bundle_json": olympos_range_bundles[1],
                "item_json": f"{olympos_item_json_root}/unit05/json/items/unit05_02.json",
            }
        )


if __name__ == "__main__":
    unittest.main()
