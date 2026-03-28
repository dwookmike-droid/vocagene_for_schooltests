from __future__ import annotations

import unittest

from vocab_test_generator.builders.exams import build_answer_key
from vocab_test_generator.builders.exams.standard import (
    AnswerKey,
    ExamPaper,
    build_standard_answer_key,
    build_standard_exam_paper,
)
from vocab_test_generator.exam_generator import build_exam
from vocab_test_generator.models import VocabEntry


class ExamGeneratorTestCase(unittest.TestCase):
    def test_standard_builder_module_returns_exam_output_models_without_writing_files(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        exam_paper = build_standard_exam_paper(entries, title="Canonical", seed=7)
        answer_key = build_standard_answer_key(entries, title="Canonical", seed=7)

        self.assertIsInstance(exam_paper, ExamPaper)
        self.assertIsInstance(answer_key, AnswerKey)
        self.assertIsNot(type(exam_paper), type(answer_key))
        self.assertEqual(exam_paper.total_count, 30)
        self.assertEqual(answer_key.total_count, 30)

    def test_answer_key_can_be_derived_from_built_exam_paper(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        exam_paper = build_standard_exam_paper(entries, title="Canonical", seed=7)
        answer_key = build_answer_key(exam_paper)

        self.assertIsInstance(answer_key, AnswerKey)
        self.assertEqual(answer_key.title, exam_paper.title)
        self.assertEqual(answer_key.questions, exam_paper.questions)
        self.assertEqual(answer_key.total_count, exam_paper.total_count)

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

    def test_build_exam_default_seed_matches_explicit_seed(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        default_seed_document = build_exam(entries, title="Contract")
        explicit_seed_document = build_exam(entries, title="Contract", seed=7)

        self.assertEqual(default_seed_document.questions, explicit_seed_document.questions)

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
        self.assertIn(multiple_choice.answer.split(". ", 1)[1], multiple_choice.choices or [])

    def test_build_exam_uses_unique_source_entries_across_sections(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        document = build_exam(entries, title="Contract", seed=7)

        source_item_numbers = [question.source_item_no for question in document.questions]
        self.assertEqual(len(source_item_numbers), len(set(source_item_numbers)))

    def test_multiple_choice_requires_four_unique_meanings(self) -> None:
        entries = [
            VocabEntry(
                item_no=index,
                word=f"word-{index}",
                meaning_ko="same-meaning",
                synonym="",
                antonym="",
                example_en="",
                example_ko="",
                source_file="sample.csv",
            )
            for index in range(1, 5)
        ]

        with self.assertRaisesRegex(ValueError, "4-choice"):
            build_standard_exam_paper(
                entries,
                title="Contract",
                count=1,
                question_type_counts={
                    "word_to_meaning": 0,
                    "meaning_to_word": 0,
                    "multiple_choice": 1,
                },
            )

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
