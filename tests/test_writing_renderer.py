from __future__ import annotations

from pathlib import Path
import re
import tempfile
import unittest

from vocab_test_generator.models import VocabEntry
from vocab_test_generator.writing_renderer import write_writing_sheet_set


class WritingRendererTestCase(unittest.TestCase):
    def assert_regex_count(self, pattern: str, html: str, expected_count: int) -> None:
        self.assertEqual(len(re.findall(pattern, html, re.DOTALL)), expected_count)

    def test_write_writing_sheet_set_creates_four_files(self) -> None:
        entries = [
            VocabEntry(
                item_no=1,
                word="win",
                meaning_ko="이기다",
                synonym="defeat, beat",
                antonym="lose",
                example_en="",
                example_ko="",
                source_file="sample.csv",
            )
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_dir = Path(tmp_dir)
            write_writing_sheet_set(entries, "Test", output_dir)

            self.assertTrue((output_dir / "korean_writing_practice.html").exists())
            self.assertTrue((output_dir / "english_writing_practice.html").exists())
            self.assertTrue((output_dir / "korean_writing_test.html").exists())
            self.assertTrue((output_dir / "english_writing_test.html").exists())

            practice_html = (output_dir / "korean_writing_practice.html").read_text(encoding="utf-8")
            test_html = (output_dir / "korean_writing_test.html").read_text(encoding="utf-8")

            self.assertIn("한글쓰기 연습버전", practice_html)
            self.assertIn("이기다", practice_html)
            self.assertIn("defeat", practice_html)
            self.assertIn("lose", practice_html)
            self.assertIn("한글쓰기 실전버전", test_html)
            self.assertIn("&nbsp;", test_html)

    def test_write_writing_sheet_set_freezes_titles_numbering_and_print_css(self) -> None:
        entries = [
            VocabEntry(
                item_no=1,
                word="win",
                meaning_ko="이기다",
                synonym="defeat, beat",
                antonym="lose",
                example_en="",
                example_ko="",
                source_file="sample.csv",
            ),
            VocabEntry(
                item_no=2,
                word="attempt",
                meaning_ko="시도하다",
                synonym="try",
                antonym="give up",
                example_en="",
                example_ko="",
                source_file="sample.csv",
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_dir = Path(tmp_dir)

            write_writing_sheet_set(entries, "Contract", output_dir)

            practice_html = (output_dir / "english_writing_practice.html").read_text(encoding="utf-8")
            test_html = (output_dir / "english_writing_test.html").read_text(encoding="utf-8")

            self.assertIn("Contract 영어쓰기 연습버전", practice_html)
            self.assertIn("Contract 영어쓰기 실전버전", test_html)
            self.assertIn("001", practice_html)
            self.assertIn("002", practice_html)
            self.assertIn("시도하다", practice_html)
            self.assertIn("give up", practice_html)
            self.assertRegex(
                practice_html,
                re.compile(
                    r"<article[^>]*>.*?<div[^>]*>\s*시도하다\s*</div>.*?<div[^>]*>\s*attempt\s*</div>.*?</article>",
                    re.DOTALL,
                ),
            )
            self.assertRegex(
                test_html,
                re.compile(
                    r"<article[^>]*>.*?<div[^>]*>\s*시도하다\s*</div>.*?<div[^>]*>\s*&nbsp;\s*</div>.*?</article>",
                    re.DOTALL,
                ),
            )
            self.assertNotIn(">attempt<", test_html)
            self.assert_regex_count(r"<div[^>]*>\s*&nbsp;\s*</div>", test_html, 2)
            self.assertIn("@media print", practice_html)
            self.assertIn("@media print", test_html)


if __name__ == "__main__":
    unittest.main()
