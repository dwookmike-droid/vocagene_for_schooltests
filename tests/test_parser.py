from __future__ import annotations

from pathlib import Path
import unittest

from vocab_test_generator.domain.review import ReviewRow
from vocab_test_generator.domain.worksheet import WritingSheetDocument, WritingSheetSet
from vocab_test_generator.ingest.raw_text_parser import (
    BODY_RE as INGEST_BODY_RE,
    HEADER_RE as INGEST_HEADER_RE,
    ITEM_RE as INGEST_ITEM_RE,
    SECTION_RANGE_RE as INGEST_SECTION_RANGE_RE,
    parse_raw_text_to_review_rows as parse_from_ingest,
)
from vocab_test_generator.models import ReviewRow as LegacyReviewRow
from vocab_test_generator.models import WritingSheetDocument as LegacyWritingSheetDocument
from vocab_test_generator.models import WritingSheetSet as LegacyWritingSheetSet
from vocab_test_generator.parser import (
    BODY_RE,
    HEADER_RE,
    ITEM_RE,
    SECTION_RANGE_RE,
    parse_raw_text_to_review_rows,
)


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_SAMPLE = ROOT_DIR / "data" / "samples" / "raw" / "ybm_english1_lesson3_raw.txt"


class ParserTestCase(unittest.TestCase):
    def test_domain_and_ingest_import_paths_return_review_rows(self) -> None:
        rows = parse_from_ingest(RAW_SAMPLE.read_text(encoding="utf-8"))

        self.assertTrue(rows)
        self.assertIs(LegacyReviewRow, ReviewRow)
        self.assertTrue(all(isinstance(row, ReviewRow) for row in rows))

    def test_legacy_parser_module_re_exports_pattern_constants(self) -> None:
        self.assertIs(HEADER_RE, INGEST_HEADER_RE)
        self.assertIs(SECTION_RANGE_RE, INGEST_SECTION_RANGE_RE)
        self.assertIs(ITEM_RE, INGEST_ITEM_RE)
        self.assertIs(BODY_RE, INGEST_BODY_RE)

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

    def test_worksheet_domain_models_are_available_through_compatibility_shim(self) -> None:
        document = WritingSheetDocument(
            output_name="english_writing_test.html",
            title="영어 내신 단어시험",
            subtitle="영어쓰기 실전버전",
            prompt_label="한글",
            answer_label="영어",
            show_faint_answer=False,
        )
        sheet_set = WritingSheetSet(title="영어 내신 단어시험", documents=[document])

        self.assertIs(LegacyWritingSheetDocument, WritingSheetDocument)
        self.assertIs(LegacyWritingSheetSet, WritingSheetSet)
        self.assertEqual(sheet_set.documents[0].output_name, "english_writing_test.html")


if __name__ == "__main__":
    unittest.main()
