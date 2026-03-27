from __future__ import annotations

import csv
from pathlib import Path
import tempfile
import unittest

from vocab_test_generator.csv_ingest import detect_missing_item_numbers, load_vocab_entries_from_csv_dir


HEADER = [
    "번호",
    "영어",
    "한글",
    "동의어",
    "반의어",
    "본문 속 문장 (영어)",
    "본문 문장 (한글)",
]


class CsvIngestTestCase(unittest.TestCase):
    def test_load_vocab_entries_from_csv_dir_merges_and_sorts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            self._write_csv(
                root / "part2.csv",
                [
                    ["2", "in a row", "잇달아", "consecutively", "intermittently", "won in a row", "잇달아 이겼다"],
                    ["3", "professional", "전문적인", "expert", "amateur", "professional sports", "전문 스포츠"],
                ],
            )
            self._write_csv(
                root / "part1.csv",
                [
                    ["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"],
                ],
            )

            entries = load_vocab_entries_from_csv_dir(root)

        self.assertEqual([entry.item_no for entry in entries], [1, 2, 3])
        self.assertEqual(entries[0].word, "win")
        self.assertEqual(entries[1].source_file, "part2.csv")

    def test_load_vocab_entries_from_csv_dir_normalizes_na(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            self._write_csv(
                root / "part1.csv",
                [
                    ["1", "win", "이기다", "N/A", "lose", "win games", "게임을 이기다"],
                ],
            )

            entries = load_vocab_entries_from_csv_dir(root)

        self.assertEqual(entries[0].synonym, "")

    def test_detect_missing_item_numbers_respects_expected_range(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            self._write_csv(
                root / "part1.csv",
                [
                    ["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"],
                    ["3", "professional", "전문적인", "expert", "amateur", "professional sports", "전문 스포츠"],
                ],
            )

            entries = load_vocab_entries_from_csv_dir(root)

        self.assertEqual(detect_missing_item_numbers(entries, 1, 4), [2, 4])

    def test_load_vocab_entries_supports_alternate_korean_headers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            path = root / "part1.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(
                    [
                        "번호",
                        "영어 단어",
                        "한글 뜻",
                        "동의어 (2개)",
                        "반의어 (1개)",
                        "본문 속 문장 (영어)",
                        "본문 문장 (한글)",
                    ]
                )
                writer.writerow(["1", "win", "이기다", "defeat, beat", "lose", "win games", "게임을 이기다"])

            entries = load_vocab_entries_from_csv_dir(root)

        self.assertEqual(entries[0].word, "win")
        self.assertEqual(entries[0].meaning_ko, "이기다")

    def _write_csv(self, path: Path, rows: list[list[str]]) -> None:
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(HEADER)
            writer.writerows(rows)


if __name__ == "__main__":
    unittest.main()
