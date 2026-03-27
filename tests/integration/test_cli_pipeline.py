from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from tests.integration import CliIntegrationTestCase, SOURCE_HEADER, VOCAB_HEADER


class CanonicalGroupedCliPipelineTestCase(CliIntegrationTestCase):
    """Intentional red tests until Task 3 lands the grouped CLI surface."""

    def test_grouped_ingest_raw_to_review_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            raw_path = root / "raw.txt"
            raw_path.write_text("[Lesson 3]\n[1~3]\n1. win (이기다)\nbroken line\n3. lose (지다)\n", encoding="utf-8")
            output_path = root / "review.csv"

            result = self.run_cli("ingest", "raw-to-review", raw_path, output_path)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())


class LegacyCliCompatibilitySmokeTestCase(CliIntegrationTestCase):
    def test_legacy_raw_to_review_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            raw_path = root / "raw.txt"
            raw_path.write_text("[Lesson 3]\n[1~1]\n1. win (이기다)\n", encoding="utf-8")
            output_path = root / "review.csv"

            result = self.run_cli("raw-to-review", raw_path, output_path)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())

    def test_legacy_csv_dir_to_vocab_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_dir = root / "csv"
            self.write_csv(
                input_dir / "part1.csv",
                SOURCE_HEADER,
                [["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"]],
            )
            output_path = root / "vocab.csv"

            result = self.run_cli("csv-dir-to-vocab", input_dir, output_path)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())

    def test_legacy_vocab_to_html_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "standard"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(30))

            result = self.run_cli("vocab-to-html", vocab_path, output_dir, "--title", "Legacy Standard")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                sorted(path.name for path in output_dir.glob("*.html")),
                ["answer_sheet.html", "student_test.html"],
            )

    def test_legacy_vocab_to_relations_html_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "relations"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(30))

            result = self.run_cli("vocab-to-relations-html", vocab_path, output_dir, "--title", "Legacy Relations")

            self.assertEqual(result.returncode, 0, result.stderr)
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

    def test_legacy_vocab_to_writing_html_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "writing"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(3))

            result = self.run_cli("vocab-to-writing-html", vocab_path, output_dir, "--title", "Legacy Writing")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                sorted(path.name for path in output_dir.glob("*.html")),
                [
                    "english_writing_practice.html",
                    "english_writing_test.html",
                    "korean_writing_practice.html",
                    "korean_writing_test.html",
                ],
            )


if __name__ == "__main__":
    unittest.main()
