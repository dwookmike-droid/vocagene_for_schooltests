from __future__ import annotations

from pathlib import Path
import unittest

from vocab_test_generator.parser import parse_raw_text_to_review_rows


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_SAMPLE = ROOT_DIR / "samples" / "raw" / "ybm_english1_lesson3_raw.txt"


class ParserTestCase(unittest.TestCase):
    def test_raw_sample_produces_expected_review_flags(self) -> None:
        rows = parse_raw_text_to_review_rows(RAW_SAMPLE.read_text(encoding="utf-8"))
        rows_by_item = {row.item_no: row for row in rows if row.item_no is not None}

        self.assertEqual(rows_by_item[1].word, "win")
        self.assertEqual(rows_by_item[29].issue_code, "encoding_corruption")
        self.assertEqual(rows_by_item[30].issue_code, "missing_sequence_gap")
        self.assertEqual(rows_by_item[81].issue_code, "missing_sequence_gap")
        self.assertEqual(rows_by_item[94].word, "consist of")
        self.assertEqual(rows_by_item[94].issue_code, "item_number_inferred")
        self.assertEqual(rows_by_item[100].parse_status, "ok")
        self.assertEqual(rows_by_item[145].word, "machine")


if __name__ == "__main__":
    unittest.main()
