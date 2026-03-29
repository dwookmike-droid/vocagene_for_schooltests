from __future__ import annotations

from pathlib import Path
import re
import tempfile
import unittest

from vocab_test_generator.builders.worksheets import build_writing_sheet_set
from vocab_test_generator.models import VocabEntry
from vocab_test_generator.render.markdown.writing_sheet import render_writing_sheet_markdown
from vocab_test_generator.render.html.writing_sheet import render_writing_sheet_html
from vocab_test_generator.writing_renderer import write_writing_sheet_set


class WritingRendererTestCase(unittest.TestCase):
    def assert_regex_count(self, pattern: str, html: str, expected_count: int) -> None:
        self.assertEqual(len(re.findall(pattern, html, re.DOTALL)), expected_count)

    def extract_item_blocks(self, html: str) -> list[str]:
        return re.findall(r"<article[^>]*>(.*?)</article>", html, re.DOTALL)

    def test_build_writing_sheet_set_constructs_documents_without_filesystem_access(self) -> None:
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

        worksheet_set = build_writing_sheet_set(entries, "Builder Contract")

        self.assertEqual(worksheet_set.title, "Builder Contract")
        self.assertEqual(
            [document.output_name for document in worksheet_set.documents],
            [
                "korean_writing_practice.html",
                "english_writing_practice.html",
                "korean_writing_test.html",
                "english_writing_test.html",
            ],
        )
        self.assertEqual(
            [document.subtitle for document in worksheet_set.documents],
            [
                "한글쓰기 연습버전",
                "영어쓰기 연습버전",
                "한글쓰기 실전버전",
                "영어쓰기 실전버전",
            ],
        )
        self.assertEqual(
            [(document.prompt_label, document.answer_label) for document in worksheet_set.documents],
            [("영어", "한글"), ("한글", "영어"), ("영어", "한글"), ("한글", "영어")],
        )
        self.assertEqual(
            [document.show_faint_answer for document in worksheet_set.documents],
            [True, True, False, False],
        )
        self.assertEqual(len(worksheet_set.documents[0].rows), 1)
        self.assertEqual(worksheet_set.documents[0].rows[0].prompt, "win")
        self.assertEqual(worksheet_set.documents[0].rows[0].answer, "이기다")
        self.assertEqual(worksheet_set.documents[0].rows[0].synonym, "defeat")
        self.assertEqual(worksheet_set.documents[0].rows[0].antonym, "lose")

    def test_render_writing_sheet_html_renders_built_document(self) -> None:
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

        worksheet_set = build_writing_sheet_set(entries, "Renderer Contract")
        html = render_writing_sheet_html(worksheet_set.documents[0])

        self.assertIn("Renderer Contract 한글쓰기 연습버전", html)
        self.assertIn("@page { size: A4; margin: 12mm; }", html)
        self.assertIn("page--practice", html)
        self.assertIn("sheet--practice", html)
        self.assertIn('"Noto Sans KR"', html)
        self.assertIn("grid-template-columns: repeat(2, minmax(0, 1fr));", html)
        self.assertIn(">win<", html)
        self.assertIn(">이기다<", html)
        self.assertIn("defeat", html)
        self.assertIn("lose", html)
        self.assertIn("Synonym", html)
        self.assertIn("Antonym", html)
        self.assertNotIn("Georgia", html)
        self.assertNotIn("linear-gradient", html)
        self.assertNotIn("box-shadow", html)

    def test_render_writing_sheet_markdown_preserves_structure_and_mode_contract(self) -> None:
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

        worksheet_set = build_writing_sheet_set(entries, "Markdown Contract")

        practice_md = render_writing_sheet_markdown(worksheet_set.documents[0], variant="korean_writing_practice")
        english_md = render_writing_sheet_markdown(worksheet_set.documents[1], variant="english_writing_practice")
        test_md = render_writing_sheet_markdown(worksheet_set.documents[2], variant="korean_writing_test")

        self.assertIn("# Markdown Contract 한글쓰기 연습버전", practice_md)
        self.assertIn("- document_kind: writing_sheet", practice_md)
        self.assertIn("- variant: korean_writing_practice", practice_md)
        self.assertIn("- mode: practice", practice_md)
        self.assertIn("- direction: english_to_korean", practice_md)
        self.assertIn("### Item 1", practice_md)
        self.assertIn("- prompt: win", practice_md)
        self.assertIn("- hint: synonym: defeat", practice_md)
        self.assertIn("- hint: antonym: lose", practice_md)
        self.assertIn("- answer: 이기다", practice_md)

        self.assertIn("# Markdown Contract 영어쓰기 연습버전", english_md)
        self.assertIn("- variant: english_writing_practice", english_md)
        self.assertIn("- direction: korean_to_english", english_md)
        self.assertIn("- prompt: 이기다", english_md)
        self.assertIn("- answer: win", english_md)

        self.assertIn("# Markdown Contract 한글쓰기 실전버전", test_md)
        self.assertIn("- variant: korean_writing_test", test_md)
        self.assertIn("- mode: test", test_md)
        self.assertIn("- direction: english_to_korean", test_md)
        self.assertIn("### Item 1", test_md)
        self.assertIn("- prompt: win", test_md)
        self.assertIn("- answer_line: true", test_md)
        self.assertNotIn("- hint:", test_md)
        self.assertNotIn("- answer: 이기다", test_md)

    def test_render_writing_sheet_markdown_escapes_multiline_values(self) -> None:
        entries = [
            VocabEntry(
                item_no=1,
                word="win\nagain",
                meaning_ko="이기다\n반복",
                synonym="defeat\nbeat",
                antonym="lose\nfall",
                example_en="",
                example_ko="",
                source_file="sample.csv",
            )
        ]

        worksheet_set = build_writing_sheet_set(entries, "Markdown\nContract")
        practice_md = render_writing_sheet_markdown(worksheet_set.documents[0], variant="korean_writing_practice")
        test_md = render_writing_sheet_markdown(worksheet_set.documents[2], variant="korean_writing_test")

        self.assertIn("# Markdown\\nContract 한글쓰기 연습버전", practice_md)
        self.assertIn("- prompt: win\\nagain", practice_md)
        self.assertIn("- hint: synonym: defeat\\nbeat", practice_md)
        self.assertIn("- hint: antonym: lose\\nfall", practice_md)
        self.assertIn("- answer: 이기다\\n반복", practice_md)
        self.assertIn("# Markdown\\nContract 한글쓰기 실전버전", test_md)
        self.assertIn("- prompt: win\\nagain", test_md)
        self.assertIn("- answer_line: true", test_md)

    def test_write_writing_sheet_set_creates_four_html_and_four_markdown_files(self) -> None:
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
            self.assertTrue((output_dir / "korean_writing_practice.md").exists())
            self.assertTrue((output_dir / "english_writing_practice.md").exists())
            self.assertTrue((output_dir / "korean_writing_test.md").exists())
            self.assertTrue((output_dir / "english_writing_test.md").exists())

            practice_html = (output_dir / "korean_writing_practice.html").read_text(encoding="utf-8")
            test_html = (output_dir / "korean_writing_test.html").read_text(encoding="utf-8")
            practice_md = (output_dir / "korean_writing_practice.md").read_text(encoding="utf-8")
            test_md = (output_dir / "korean_writing_test.md").read_text(encoding="utf-8")

            self.assertIn("한글쓰기 연습버전", practice_html)
            self.assertIn("이기다", practice_html)
            self.assertIn("defeat", practice_html)
            self.assertIn("lose", practice_html)
            self.assertIn("page--practice", practice_html)
            self.assertIn("sheet--practice", practice_html)
            self.assertIn("# Test 한글쓰기 연습버전", practice_md)
            self.assertIn("- document_kind: writing_sheet", practice_md)
            self.assertIn("- variant: korean_writing_practice", practice_md)
            self.assertIn("- mode: practice", practice_md)
            self.assertIn("- direction: english_to_korean", practice_md)
            self.assertIn("- answer: 이기다", practice_md)
            self.assertIn("- hint: synonym: defeat", practice_md)
            self.assertIn("- hint: antonym: lose", practice_md)
            self.assertIn("한글쓰기 실전버전", test_html)
            self.assertIn("page--test", test_html)
            self.assertIn("sheet--test", test_html)
            self.assertIn(".sheet--test {", test_html)
            self.assertIn("grid-template-columns: 1fr;", test_html)
            self.assertIn("&nbsp;", test_html)
            self.assertNotIn("Synonym", test_html)
            self.assertNotIn("Antonym", test_html)
            self.assertNotIn("defeat", test_html)
            self.assertNotIn("lose", test_html)
            self.assertIn("# Test 한글쓰기 실전버전", test_md)
            self.assertIn("- variant: korean_writing_test", test_md)
            self.assertIn("- mode: test", test_md)
            self.assertIn("- direction: english_to_korean", test_md)
            self.assertIn("- answer_line: true", test_md)
            self.assertNotIn("- hint:", test_md)
            self.assertNotIn("- answer: 이기다", test_md)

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
            self.assertIn("page--practice", practice_html)
            self.assertIn("page--test", test_html)
            self.assertIn(".page--test .answer {", test_html)
            self.assertIn("min-height: 30px;", test_html)
            practice_items = self.extract_item_blocks(practice_html)
            test_items = self.extract_item_blocks(test_html)

            self.assertEqual(len(practice_items), 2)
            self.assertEqual(len(test_items), 2)
            self.assertIn("시도하다", practice_items[1])
            self.assertIn(">attempt<", practice_items[1])
            self.assertIn("시도하다", test_items[1])
            self.assertIn("&nbsp;", test_items[1])
            self.assertNotIn(">attempt<", test_items[1])
            self.assert_regex_count(r"<div[^>]*>\s*&nbsp;\s*</div>", test_html, 2)
            self.assertIn("@media print", practice_html)
            self.assertIn("@media print", test_html)
            self.assertNotIn("Synonym", test_html)
            self.assertNotIn("Antonym", test_html)


if __name__ == "__main__":
    unittest.main()
