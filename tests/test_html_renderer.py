from __future__ import annotations

import re
import unittest

from vocab_test_generator.html_renderer import _render_exam_html
from vocab_test_generator.models import ExamDocument, ExamQuestion


class HtmlRendererTestCase(unittest.TestCase):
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

        self.assertIn("<title>Contract 시험지</title>", html)
        self.assertIn("문항 수: 3", html)
        self.assertEqual(re.findall(r"총 (\d+)문항", html), ["1", "1", "1"])
        self.assertIn("@media print", html)
        self.assertEqual(html.count('class="answer-line"'), 2)
        self.assertEqual(html.count('class="choices"'), 1)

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

        self.assertEqual(
            re.findall(r"Section \d+", html),
            ["Section 1", "Section 2", "Section 3", "Section 4"],
        )


if __name__ == "__main__":
    unittest.main()
