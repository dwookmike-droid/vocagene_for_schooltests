from __future__ import annotations

import unittest

from vocab_test_generator.exam_generator import build_exam
from vocab_test_generator.models import VocabEntry


class ExamGeneratorTestCase(unittest.TestCase):
    def test_build_exam_default_contract_uses_three_sections_of_ten(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        document = build_exam(entries, title="Contract", seed=7)

        self.assertEqual(document.title, "Contract")
        self.assertEqual(document.total_count, 30)
        self.assertEqual([question.question_no for question in document.questions], list(range(1, 31)))
        counts = {}
        for question in document.questions:
            counts[question.question_type] = counts.get(question.question_type, 0) + 1
        self.assertEqual(counts, {"word_to_meaning": 10, "meaning_to_word": 10, "multiple_choice": 10})

    def test_build_exam_creates_requested_count(self) -> None:
        entries = [self._entry(index) for index in range(1, 13)]
        document = build_exam(entries, title="Test", count=9, seed=3)

        self.assertEqual(document.total_count, 9)
        self.assertEqual(document.questions[0].question_type, "word_to_meaning")
        self.assertEqual(document.questions[2].question_type, "word_to_meaning")
        self.assertEqual(document.questions[3].question_type, "meaning_to_word")
        self.assertEqual(document.questions[6].question_type, "multiple_choice")

    def test_multiple_choice_contains_unique_choices_and_answer(self) -> None:
        entries = [self._entry(index) for index in range(1, 12)]
        document = build_exam(entries, title="Test", count=6, seed=9)
        multiple_choice = next(question for question in document.questions if question.question_type == "multiple_choice")

        self.assertEqual(len(multiple_choice.choices or []), 4)
        self.assertEqual(len(set(multiple_choice.choices or [])), 4)
        self.assertIn("뜻", multiple_choice.answer)

    def test_build_exam_respects_explicit_type_counts(self) -> None:
        entries = [self._entry(index) for index in range(1, 21)]
        document = build_exam(
            entries,
            title="Test",
            count=9,
            seed=5,
            question_type_counts={
                "word_to_meaning": 4,
                "meaning_to_word": 3,
                "multiple_choice": 2,
            },
        )

        counts = {}
        for question in document.questions:
            counts[question.question_type] = counts.get(question.question_type, 0) + 1

        self.assertEqual(counts["word_to_meaning"], 4)
        self.assertEqual(counts["meaning_to_word"], 3)
        self.assertEqual(counts["multiple_choice"], 2)
        self.assertEqual(document.questions[0].question_type, "word_to_meaning")
        self.assertEqual(document.questions[-1].question_type, "multiple_choice")

    def _entry(self, index: int) -> VocabEntry:
        return VocabEntry(
            item_no=index,
            word=f"word-{index}",
            meaning_ko=f"뜻-{index}",
            synonym="",
            antonym="",
            example_en="",
            example_ko="",
            source_file="sample.csv",
        )


if __name__ == "__main__":
    unittest.main()
