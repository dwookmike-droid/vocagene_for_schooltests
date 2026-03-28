from __future__ import annotations

import unittest
from pathlib import Path

from vocab_test_generator.delivery.midterm_manifest import (
    DELIVERY_ROOT_NAME,
    REPRESENTATIVE_TARGETS,
    load_midterm_manifest,
)


class MidtermManifestContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest_path = Path("data/delivery/dongdaejeon_g2_midterm_2026_1.json")

    def test_delivery_root_name(self) -> None:
        self.assertEqual(DELIVERY_ROOT_NAME, "동대전고2-2026-1학기-중간고사-단어시험")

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
        self.assertEqual(
            set(manifest.representative_targets),
            {"한글쓰기-실전", "영어쓰기-실전", "동의어-시험", "반의어-시험"},
        )

    def test_missing_representative_mapping_raises_value_error(self) -> None:
        manifest_data = self.manifest_path.read_text(encoding="utf-8")
        broken_path = Path("data/delivery/.tmp-broken-midterm.json")
        broken_path.write_text(
            manifest_data.replace('"representative_targets"', '"representative_targets_missing"'),
            encoding="utf-8",
        )
        try:
            with self.assertRaises(ValueError):
                load_midterm_manifest(broken_path)
        finally:
            broken_path.unlink(missing_ok=True)

    def test_ybm_lesson3_fr_sentinels_are_baked_in(self) -> None:
        manifest = load_midterm_manifest(self.manifest_path)
        self.assertEqual(
            manifest.fr_validation_sentinels,
            ("seam", "seams", "Magnus", "sweet spot"),
        )


if __name__ == "__main__":
    unittest.main()
