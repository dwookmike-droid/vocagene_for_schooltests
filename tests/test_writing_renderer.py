from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from vocab_test_generator.models import VocabEntry
from vocab_test_generator.writing_renderer import write_writing_sheet_set


class WritingRendererTestCase(unittest.TestCase):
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

            self.assertIn("이기다", practice_html)
            self.assertIn("defeat", practice_html)
            self.assertIn("lose", practice_html)
            self.assertIn("한글쓰기 실전버전", test_html)
            self.assertIn("&nbsp;", test_html)


if __name__ == "__main__":
    unittest.main()
