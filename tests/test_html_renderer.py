from __future__ import annotations

import csv
import re
import tempfile
import unittest
from pathlib import Path

from vocab_test_generator.application.commands.build_relations_exam import run_with_paths as build_relations_with_paths
from vocab_test_generator.application.commands.build_standard_exam import run_with_paths as build_standard_with_paths
from vocab_test_generator.application.options import VOCAB_CSV_HEADER
from vocab_test_generator.builders.exams.standard import build_standard_answer_key, build_standard_exam_paper
from vocab_test_generator.domain.exam import AnswerKey, ExamPaper
from vocab_test_generator.html_renderer import _render_exam_html
from vocab_test_generator.models import ExamDocument, ExamQuestion, VocabEntry
from vocab_test_generator.render.html.answer_key import render_answer_key_html
from vocab_test_generator.render.html.exam_paper import render_exam_paper_html
from vocab_test_generator.render.markdown.answer_key import render_answer_key_markdown
from vocab_test_generator.render.markdown.exam_paper import render_exam_paper_markdown


class HtmlRendererTestCase(unittest.TestCase):
    def normalized_text(self, html: str) -> str:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()

    def assert_text_order(self, text: str, texts: list[str]) -> None:
        positions = [text.index(item) for item in texts]
        self.assertEqual(positions, sorted(positions))

    def assert_regex_count(self, pattern: str, html: str, expected_count: int) -> None:
        self.assertEqual(len(re.findall(pattern, html, re.DOTALL)), expected_count)

    def test_render_modules_accept_exam_output_models(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        exam_html = render_exam_paper_html(build_standard_exam_paper(entries, title="Canonical", seed=7))
        answer_html = render_answer_key_html(build_standard_answer_key(entries, title="Canonical", seed=7))

        self.assertIn("Canonical 시험지", self.normalized_text(exam_html))
        self.assertIn("Canonical 정답지", self.normalized_text(answer_html))

    def test_render_modules_accept_domain_exam_output_models(self) -> None:
        exam_paper = ExamPaper(
            title="Domain Canonical",
            total_count=1,
            questions=[ExamQuestion(1, "word_to_meaning", "word-1", "뜻-1", 1)],
        )
        answer_key = AnswerKey(
            title="Domain Canonical",
            total_count=1,
            questions=[ExamQuestion(1, "word_to_meaning", "word-1", "뜻-1", 1)],
        )

        exam_html = render_exam_paper_html(exam_paper)
        answer_html = render_answer_key_html(answer_key)

        self.assertIn("Domain Canonical 시험지", self.normalized_text(exam_html))
        self.assertIn("Domain Canonical 정답지", self.normalized_text(answer_html))

    def test_render_exam_markdown_preserves_section_order_question_types_and_choices(self) -> None:
        document = ExamDocument(
            title="Contract",
            total_count=4,
            questions=[
                ExamQuestion(1, "word_to_meaning", "word-1", "뜻-1", 1),
                ExamQuestion(2, "multiple_choice", "word-2", "A. 뜻-2", 2, ["뜻-2", "뜻-x", "뜻-y", "뜻-z"]),
                ExamQuestion(3, "word_to_synonym", "word-3", "syn-3", 3),
                ExamQuestion(4, "synonym_choice", "word-4의 동의어", "B. syn-4", 4, ["syn-x", "syn-4", "syn-y", "syn-z"]),
            ],
        )

        markdown = render_exam_paper_markdown(document, variant="student_test")

        self.assertIn("# Contract 시험지", markdown)
        self.assertIn("- document_kind: exam_paper", markdown)
        self.assertIn("- variant: student_test", markdown)
        self.assertIn("- total_questions: 4", markdown)
        self.assertIn("## Section 1 | 영어를 보고 뜻 쓰기", markdown)
        self.assertIn("## Section 2 | 객관식 뜻 고르기", markdown)
        self.assertIn("## Section 3 | 단어를 보고 동의어 쓰기", markdown)
        self.assertIn("## Section 4 | 객관식 동의어 고르기", markdown)
        self.assertEqual(
            re.findall(r"### Question (\d+)\n- type: ([^\n]+)", markdown),
            [
                ("1", "word_to_meaning"),
                ("2", "multiple_choice"),
                ("3", "word_to_synonym"),
                ("4", "synonym_choice"),
            ],
        )
        self.assertIn("- choice A: 뜻-2", markdown)
        self.assertIn("- choice B: syn-4", markdown)
        self.assertEqual(markdown.count("- answer_line: true"), 4)

    def test_render_exam_markdown_escapes_multiline_values_into_single_line_fields(self) -> None:
        document = ExamDocument(
            title="Contract\nTitle",
            total_count=1,
            questions=[
                ExamQuestion(1, "multiple_choice", "line1\nline2", "A. answer", 1, ["뜻-1\n보충", "뜻-x", "뜻-y", "뜻-z"]),
            ],
        )

        markdown = render_exam_paper_markdown(document, variant="student_test")

        self.assertIn("# Contract\\nTitle 시험지", markdown)
        self.assertIn("- prompt: line1\\nline2", markdown)
        self.assertIn("- choice A: 뜻-1\\n보충", markdown)
        self.assertNotIn("- prompt: line1\nline2", markdown)

    def test_render_answer_key_markdown_preserves_prompt_and_answer_rows(self) -> None:
        document = AnswerKey(
            title="Contract",
            total_count=3,
            questions=[
                ExamQuestion(1, "word_to_meaning", "word-1", "뜻-1", 1),
                ExamQuestion(2, "meaning_to_word", "뜻-2", "word-2", 2),
                ExamQuestion(3, "multiple_choice", "word-3", "A. 뜻-3", 3, ["뜻-3", "뜻-x", "뜻-y", "뜻-z"]),
            ],
        )

        markdown = render_answer_key_markdown(document, variant="answer_sheet")

        self.assertIn("# Contract 정답지", markdown)
        self.assertIn("- document_kind: answer_key", markdown)
        self.assertIn("- variant: answer_sheet", markdown)
        self.assertIn("- total_answers: 3", markdown)
        self.assertEqual(
            re.findall(r"### (\d+)\n- prompt: ([^\n]+)\n- answer: ([^\n]+)", markdown),
            [
                ("1", "word-1", "뜻-1"),
                ("2", "뜻-2", "word-2"),
                ("3", "word-3", "A. 뜻-3"),
            ],
        )

    def test_render_answer_key_markdown_escapes_multiline_values(self) -> None:
        document = AnswerKey(
            title="Contract\nTitle",
            total_count=1,
            questions=[ExamQuestion(1, "word_to_meaning", "word-1\nalt", "뜻-1\n보충", 1)],
        )

        markdown = render_answer_key_markdown(document, variant="answer_sheet")

        self.assertIn("# Contract\\nTitle 정답지", markdown)
        self.assertIn("- prompt: word-1\\nalt", markdown)
        self.assertIn("- answer: 뜻-1\\n보충", markdown)

    def test_build_standard_exam_writes_html_and_markdown_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_dir = Path(tmp_dir)
            input_path = temp_dir / "normalized_vocab.csv"
            output_dir = temp_dir / "standard"
            self._write_vocab_csv(input_path, [self._entry(index, include_relations=True) for index in range(1, 7)])

            build_standard_with_paths(
                input_path,
                output_dir,
                title="Contract",
                count=6,
                seed=7,
                word_to_meaning=None,
                meaning_to_word=None,
                multiple_choice=None,
            )

            self.assertEqual(sorted(path.name for path in output_dir.glob("*.html")), ["answer_sheet.html", "student_test.html"])
            self.assertEqual(sorted(path.name for path in output_dir.glob("*.md")), ["answer_sheet.md", "student_test.md"])
            self.assertIn("- variant: student_test", (output_dir / "student_test.md").read_text(encoding="utf-8"))
            self.assertIn("- document_kind: exam_paper", (output_dir / "student_test.md").read_text(encoding="utf-8"))
            self.assertIn("- variant: answer_sheet", (output_dir / "answer_sheet.md").read_text(encoding="utf-8"))
            self.assertIn("- document_kind: answer_key", (output_dir / "answer_sheet.md").read_text(encoding="utf-8"))

    def test_build_relations_exam_writes_html_and_markdown_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_dir = Path(tmp_dir)
            input_path = temp_dir / "normalized_vocab.csv"
            output_dir = temp_dir / "relations"
            self._write_vocab_csv(input_path, [self._entry(index, include_relations=True) for index in range(1, 7)])

            build_relations_with_paths(
                input_path,
                output_dir,
                title="Contract",
                synonym_count=2,
                antonym_count=2,
                mixed_count=4,
            )

            self.assertEqual(
                sorted(path.name for path in output_dir.glob("*.html")),
                [
                    "antonym_answers.html",
                    "antonym_test.html",
                    "mixed_relations_answers.html",
                    "mixed_relations_test.html",
                    "synonym_answers.html",
                    "synonym_test.html",
                ],
            )
            self.assertEqual(
                sorted(path.name for path in output_dir.glob("*.md")),
                [
                    "antonym_answers.md",
                    "antonym_test.md",
                    "mixed_relations_answers.md",
                    "mixed_relations_test.md",
                    "synonym_answers.md",
                    "synonym_test.md",
                ],
            )
            self.assertIn("- variant: synonym_test", (output_dir / "synonym_test.md").read_text(encoding="utf-8"))
            self.assertIn("word_to_synonym", (output_dir / "synonym_test.md").read_text(encoding="utf-8"))
            self.assertIn("- variant: mixed_relations_test", (output_dir / "mixed_relations_test.md").read_text(encoding="utf-8"))
            self.assertIn("synonym_choice", (output_dir / "mixed_relations_test.md").read_text(encoding="utf-8"))

    def test_render_answer_key_html_is_compact_print_first(self) -> None:
        document = ExamDocument(
            title="Answer Contract",
            total_count=3,
            questions=[
                ExamQuestion(1, "word_to_meaning", "word-1", "뜻-1", 1),
                ExamQuestion(2, "meaning_to_word", "뜻-2", "word-2", 2),
                ExamQuestion(3, "multiple_choice", "word-3", "A. 뜻-3", 3, ["뜻-3", "뜻-x", "뜻-y", "뜻-z"]),
            ],
        )

        html = render_answer_key_html(document)
        text = self.normalized_text(html)

        self.assertIn("Answer Contract 정답지", text)
        self.assertIn("@page { size: A4; margin: 10mm 12mm; }", html)
        self.assertIn('font-family: "Noto Sans KR"', html)
        self.assertIn("font-size: 22px;", html)
        self.assertIn("font-size: 12px;", html)
        self.assertIn("padding: 6px 8px;", html)
        self.assertNotIn("box-shadow: 0 16px 40px", html)
        self.assertEqual(
            re.findall(r"<tr><td>\d+</td><td>[^<]+</td><td>[^<]+</td></tr>", html),
            [
                "<tr><td>1</td><td>영어 -> 뜻</td><td>뜻-1</td></tr>",
                "<tr><td>2</td><td>뜻 -> 영어</td><td>word-2</td></tr>",
                "<tr><td>3</td><td>객관식</td><td>A. 뜻-3</td></tr>",
            ],
        )

    def test_render_exam_html_freezes_title_counts_and_print_css(self) -> None:
        document = ExamDocument(
            title="Contract",
            total_count=3,
            questions=[
                ExamQuestion(1, "word_to_meaning", "word-1", "뜻-1", 1),
                ExamQuestion(2, "meaning_to_word", "뜻-2", "word-2", 2),
                ExamQuestion(3, "multiple_choice", "word-3", "A. 뜻-3", 3, ["뜻-3", "뜻-x", "뜻-y", "뜻-z"]),
            ],
        )

        html = _render_exam_html(document)
        text = self.normalized_text(html)

        self.assertIn("Contract 시험지", text)
        self.assertIn("문항 수: 3", text)
        self.assertEqual(re.findall(r"총 (\d+)문항", html), ["1", "1", "1"])
        self.assertEqual(re.findall(r"Section \d+", text), ["Section 1", "Section 2", "Section 3"])
        self.assert_text_order(text, ["영어를 보고 뜻 쓰기", "뜻을 보고 영어 쓰기", "객관식 뜻 고르기"])
        self.assertEqual(re.findall(r"\b\d+\.\s", text), ["1. ", "2. ", "3. "])
        self.assertEqual(re.findall(r"\b[A-D]\.\s", text), ["A. ", "B. ", "C. ", "D. "])
        self.assertIn("@page { size: A4; margin: 10mm 12mm; }", html)
        self.assertIn('font-family: "Noto Sans KR"', html)
        self.assertIn("column-count: 2;", html)
        self.assertIn("column-gap: 9mm;", html)
        self.assertIn("column-fill: balance;", html)
        self.assertIn("font-size: 22px;", html)
        self.assertIn("font-size: 14px;", html)
        self.assertIn("font-size: 14px;", html)
        self.assertIn("font-size: 13px;", html)
        self.assertIn("question question--full-width", html)
        self.assertIn("column-span: all;", html)
        self.assertNotIn("rgba(239, 227, 207, 0.45)", html)
        self.assertNotIn("box-shadow: 0 24px 60px", html)
        self.assertIn("뜻-3", text)
        self.assertIn("@media print", html)

    def test_render_exam_html_numbers_sections_in_display_order(self) -> None:
        document = ExamDocument(
            title="Mixed",
            total_count=4,
            questions=[
                ExamQuestion(1, "word_to_synonym", "word-1", "syn-1", 1),
                ExamQuestion(2, "word_to_antonym", "word-2", "ant-2", 2),
                ExamQuestion(3, "synonym_choice", "word-3의 동의어", "A. syn-3", 3, ["syn-3", "syn-x", "syn-y", "syn-z"]),
                ExamQuestion(4, "antonym_choice", "word-4의 반의어", "B. ant-4", 4, ["ant-x", "ant-4", "ant-y", "ant-z"]),
            ],
        )

        html = _render_exam_html(document)
        text = self.normalized_text(html)

        self.assertEqual(
            re.findall(r"Section \d+", text),
            ["Section 1", "Section 2", "Section 3", "Section 4"],
        )
        self.assertEqual(re.findall(r"총 (\d+)문항", html), ["1", "1", "1", "1"])
        self.assertEqual(html.count("question question--full-width"), 2)
        self.assertIn("column-count: 2;", html)
        self.assertNotIn("객관식 카드", html)

    def _write_vocab_csv(self, path: Path, entries: list[VocabEntry]) -> None:
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(VOCAB_CSV_HEADER)
            for entry in entries:
                writer.writerow(entry.as_csv_row())

    def _entry(self, index: int, *, include_relations: bool = False) -> VocabEntry:
        synonym = f"syn-{index}" if include_relations else ""
        antonym = f"ant-{index}" if include_relations else ""
        return VocabEntry(
            item_no=index,
            word=f"word-{index}",
            meaning_ko=f"뜻-{index}",
            synonym=synonym,
            antonym=antonym,
            example_en="",
            example_ko="",
            source_file="sample.csv",
        )


if __name__ == "__main__":
    unittest.main()
