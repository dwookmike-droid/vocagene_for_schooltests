from __future__ import annotations

import csv
from pathlib import Path
import tempfile
import unittest

from vocab_test_generator.ingest.normalized_csv_loader import load_normalized_vocab_csv as load_from_ingest
from vocab_test_generator.vocab_load import load_normalized_vocab_csv


VOCAB_HEADER = [
    "item_no",
    "word",
    "meaning_ko",
    "synonym",
    "antonym",
    "example_en",
    "example_ko",
    "source_file",
]
MISSING_REQUIRED_COLUMNS_FIXTURE = {
    "header": VOCAB_HEADER[:-1],
    "rows": [["1", "win", "이기다", "", "", "", ""]],
}
MISSING_SOURCE_FILE_FIXTURE = {
    "header": VOCAB_HEADER,
    "rows": [["1", "win", "이기다", "", "", "", "", ""]],
}


class VocabLoadTestCase(unittest.TestCase):
    def test_load_normalized_vocab_csv_accepts_blank_optional_columns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "valid.csv"
            self._write_csv(
                path,
                VOCAB_HEADER,
                [["1", "win", "이기다", "", "", "", "", "lesson3.csv"]],
            )

            entries = load_from_ingest(path)

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].synonym, "")
        self.assertEqual(entries[0].source_file, "lesson3.csv")

    def test_load_normalized_vocab_csv_requires_all_columns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "missing_columns.csv"
            self._write_csv(
                path,
                MISSING_REQUIRED_COLUMNS_FIXTURE["header"],
                MISSING_REQUIRED_COLUMNS_FIXTURE["rows"],
            )

            with self.assertRaisesRegex(ValueError, "Missing required columns"):
                load_normalized_vocab_csv(path)

    def test_load_normalized_vocab_csv_requires_non_blank_required_fields(self) -> None:
        required_cases = [
            ("item_no", ["", "win", "이기다", "", "", "", "", "lesson3.csv"]),
            ("word", ["1", "", "이기다", "", "", "", "", "lesson3.csv"]),
            ("meaning_ko", ["1", "win", "", "", "", "", "", "lesson3.csv"]),
            ("source_file", MISSING_SOURCE_FILE_FIXTURE["rows"][0]),
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            for column_name, row in required_cases:
                path = Path(tmp_dir) / f"blank_{column_name}.csv"
                self._write_csv(path, VOCAB_HEADER, [row])

                with self.subTest(column=column_name):
                    with self.assertRaisesRegex(ValueError, column_name):
                        load_normalized_vocab_csv(path)

    def test_load_normalized_vocab_csv_requires_integer_item_no(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "invalid_item_no.csv"
            self._write_csv(
                path,
                VOCAB_HEADER,
                [["one", "win", "이기다", "", "", "", "", "lesson3.csv"]],
            )

            with self.assertRaisesRegex(ValueError, "Invalid item_no"):
                load_normalized_vocab_csv(path)

    def test_shared_generation_load_path_fails_before_generation_on_schema_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            failure_cases = [
                (
                    "missing_columns",
                    MISSING_REQUIRED_COLUMNS_FIXTURE["header"],
                    MISSING_REQUIRED_COLUMNS_FIXTURE["rows"],
                    "Missing required columns",
                ),
                (
                    "blank_source_file",
                    MISSING_SOURCE_FILE_FIXTURE["header"],
                    MISSING_SOURCE_FILE_FIXTURE["rows"],
                    "source_file",
                ),
            ]
            for name, header, rows, message in failure_cases:
                path = Path(tmp_dir) / f"{name}.csv"
                self._write_csv(path, header, rows)

                with self.subTest(case=name):
                    with self.assertRaisesRegex(ValueError, message):
                        load_normalized_vocab_csv(path)

    def _write_csv(self, path: Path, header: list[str], rows: list[list[str]]) -> None:
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)


if __name__ == "__main__":
    unittest.main()
