from __future__ import annotations

import re
import unittest

from vocab_test_generator.builders.exams.standard import build_standard_answer_key, build_standard_exam_paper
from vocab_test_generator.domain.exam import AnswerKey, ExamPaper
from vocab_test_generator.html_renderer import _render_exam_html
from vocab_test_generator.models import ExamDocument, ExamQuestion, VocabEntry
from vocab_test_generator.render.html.answer_key import render_answer_key_html
from vocab_test_generator.render.html.exam_paper import render_exam_paper_html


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
        self.assert_regex_count(
            r"<article[^>]*>\s*<div[^>]*>\d+\.\s[^<]+</div>\s*<div[^>]*>\s*</div>\s*</article>",
            html,
            2,
        )
        self.assertRegex(
            html,
            re.compile(
                r"<article[^>]*>\s*<div[^>]*>3\.\sword-3</div>\s*<div[^>]*>"
                r"(?:\s*<div[^>]*>[A-D]\.\s[^<]+</div>){4}\s*</div>\s*</article>",
                re.DOTALL,
            ),
        )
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

    def _entry(self, index: int) -> VocabEntry:
        return VocabEntry(
            item_no=index,
            word=f"word-{index}",
            meaning_ko=f"뜻-{index}",
            synonym=f"syn-{index}, syn2-{index}",
            antonym=f"ant-{index}",
            example_en="",
            example_ko="",
            source_file="sample.csv",
        )


if __name__ == "__main__":
    unittest.main()
