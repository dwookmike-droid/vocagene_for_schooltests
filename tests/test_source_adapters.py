from __future__ import annotations

import unittest

from vocab_test_generator.delivery.source_adapters import (
    map_olympos_words_to_entries,
    map_ybm_csv_rows_to_entries,
)


class SourceAdaptersTestCase(unittest.TestCase):
    def test_map_ybm_csv_rows_to_entries_uses_definition_and_sentence_fields(self) -> None:
        rows = [
            {
                "word": "run",
                "definition_ko": "달리다",
                "synonyms": "jog/sprint",
                "antonyms": "walk",
                "sentence_text": "He can run fast.",
                "sentence_ko": "그는 빨리 달릴 수 있다.",
            }
        ]

        entries = map_ybm_csv_rows_to_entries(rows, source_file="ybm_lesson01.csv")

        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry.item_no, 1)
        self.assertEqual(entry.word, "run")
        self.assertEqual(entry.meaning_ko, "달리다")
        self.assertEqual(entry.example_en, "He can run fast.")
        self.assertEqual(entry.example_ko, "그는 빨리 달릴 수 있다.")
        self.assertEqual(entry.source_file, "ybm_lesson01.csv")
        self.assertEqual(entry.primary_synonym(), "jog")
        self.assertEqual(entry.primary_antonym(), "walk")

    def test_map_olympos_words_to_entries_uses_sequential_item_numbers(self) -> None:
        words = [
            {
                "item_no": "08",
                "word": "astronomy",
                "base_meaning_ko": "천문학",
                "context_meaning_ko": "천문학",
                "synonyms": "",
                "antonyms": "",
                "source_sentence_en": "He became interested in astronomy at an early age.",
                "source_sentence_ko": "그는 어린 나이에 천문학에 흥미가 생겼다.",
            },
            {
                "item_no": "08",
                "word": "origin of the world",
                "base_meaning_ko": "세계의 기원",
                "context_meaning_ko": "",
                "synonyms": "",
                "antonyms": "",
                "source_sentence_en": "He wrote a book on the origin of the world.",
                "source_sentence_ko": "그는 세상의 기원에 관한 책을 썼다.",
            },
            {
                "item_no": "08",
                "word": "observatory",
                "base_meaning_ko": "천문대",
                "context_meaning_ko": "천문대",
                "synonyms": "observing station",
                "antonyms": "open/closed",
                "source_sentence_en": "He built an observatory at Juvisy.",
                "source_sentence_ko": "그는 Juvisy에 천문대를 세웠다.",
            },
        ]

        entries = map_olympos_words_to_entries(words, slug="olympos-unit09-08.json")

        self.assertEqual([entry.item_no for entry in entries], [1, 2, 3])
        self.assertEqual([entry.word for entry in entries], ["astronomy", "origin of the world", "observatory"])
        self.assertEqual([entry.source_file for entry in entries], ["olympos-unit09-08.json"] * 3)
        self.assertEqual(entries[1].meaning_ko, "세계의 기원")
        self.assertEqual(entries[2].primary_synonym(), "observing station")
        self.assertEqual(entries[2].primary_antonym(), "open")


if __name__ == "__main__":
    unittest.main()
