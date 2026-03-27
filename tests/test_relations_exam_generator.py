from __future__ import annotations

import unittest
from typing import Optional

from vocab_test_generator.models import VocabEntry
from vocab_test_generator.relations_exam_generator import (
    build_antonym_exam,
    build_mixed_relations_exam,
    build_synonym_exam,
)


class RelationsExamGeneratorTestCase(unittest.TestCase):
    def test_build_relations_default_contract_balances_relation_sections(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        synonym_document = build_synonym_exam(entries, title="Synonym")
        antonym_document = build_antonym_exam(entries, title="Antonym")
        mixed_document = build_mixed_relations_exam(entries, title="Mixed")

        self.assertEqual(synonym_document.total_count, 30)
        self.assertEqual(antonym_document.total_count, 30)
        self.assertEqual(mixed_document.total_count, 30)
        self.assertEqual(
            [question.question_type for question in synonym_document.questions[:2]],
            ["word_to_synonym", "word_to_synonym"],
        )
        self.assertEqual(
            [question.question_type for question in antonym_document.questions[:2]],
            ["word_to_antonym", "word_to_antonym"],
        )
        mixed_counts = {}
        for question in mixed_document.questions:
            mixed_counts[question.question_type] = mixed_counts.get(question.question_type, 0) + 1
        self.assertEqual(
            mixed_counts,
            {
                "word_to_synonym": 10,
                "word_to_antonym": 10,
                "synonym_choice": 5,
                "antonym_choice": 5,
            },
        )

    def test_build_synonym_exam_creates_two_sections(self) -> None:
        entries = [self._entry(index) for index in range(1, 21)]
        document = build_synonym_exam(entries, title="Synonym", count=10, seed=3)

        self.assertEqual(document.total_count, 10)
        self.assertEqual(document.questions[0].question_type, "word_to_synonym")
        self.assertEqual(document.questions[-1].question_type, "synonym_to_word")
        self.assertTrue(all(question.answer for question in document.questions))

    def test_build_antonym_exam_skips_missing_antonyms(self) -> None:
        entries = [self._entry(index, antonym="" if index % 5 == 0 else f"ant-{index}") for index in range(1, 25)]
        document = build_antonym_exam(entries, title="Antonym", count=10, seed=5)

        self.assertEqual(document.total_count, 10)
        self.assertTrue(all(question.answer for question in document.questions))

    def test_build_mixed_relations_exam_contains_choice_section(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]
        document = build_mixed_relations_exam(entries, title="Mixed", count=12, seed=7)

        self.assertEqual(document.total_count, 12)
        self.assertTrue(any(question.question_type in {"synonym_choice", "antonym_choice"} for question in document.questions))
        self.assertTrue(all(question.answer for question in document.questions))

    def test_build_mixed_relations_exam_uses_unique_source_entries(self) -> None:
        entries = [self._entry(index) for index in range(1, 31)]

        document = build_mixed_relations_exam(entries, title="Mixed", count=12, seed=7)

        source_item_numbers = [question.source_item_no for question in document.questions]
        self.assertEqual(len(source_item_numbers), len(set(source_item_numbers)))

    def _entry(self, index: int, antonym: Optional[str] = None) -> VocabEntry:
        return VocabEntry(
            item_no=index,
            word=f"word-{index}",
            meaning_ko=f"뜻-{index}",
            synonym=f"syn-{index}, syn2-{index}",
            antonym=f"ant-{index}" if antonym is None else antonym,
            example_en="",
            example_ko="",
            source_file="sample.csv",
        )


if __name__ == "__main__":
    unittest.main()
