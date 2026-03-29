from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from tests.integration import CliIntegrationTestCase, PROJECT_ROOT, SOURCE_HEADER, VOCAB_HEADER


class DocumentationContractTestCase(unittest.TestCase):
    def test_readme_mentions_canonical_cli_and_blessed_test_command(self) -> None:
        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        plan = (
            PROJECT_ROOT / "docs" / "superpowers" / "plans" / "2026-03-27-internal-cli-platform.md"
        ).read_text(encoding="utf-8")

        self.assertIn("vocab-review ingest raw-to-review", readme)
        self.assertIn("vocab-review ingest csv-dir-to-vocab", readme)
        self.assertIn("vocab-review build exam standard", readme)
        self.assertIn("vocab-review build exam relations", readme)
        self.assertIn("vocab-review build worksheet writing", readme)
        self.assertIn("PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'", readme)
        self.assertIn("data/samples/source_csv", readme)
        self.assertIn("student_test.md", readme)
        self.assertIn("synonym_test.md", readme)
        self.assertIn("english_writing_test.md", readme)
        self.assertNotIn("data/samples/review", readme)
        self.assertIn("data/samples/source_csv", plan)
        self.assertNotIn("data/samples/review", plan)


class CanonicalGroupedCliPipelineTestCase(CliIntegrationTestCase):
    def test_grouped_ingest_raw_to_review_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            raw_path = root / "raw.txt"
            raw_path.write_text("[Lesson 3]\n[1~3]\n1. win (이기다)\nbroken line\n3. lose (지다)\n", encoding="utf-8")
            output_path = root / "review.csv"

            result = self.run_cli("ingest", "raw-to-review", raw_path, output_path)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())

    def test_grouped_ingest_csv_dir_to_vocab_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_dir = root / "csv"
            output_path = root / "vocab.csv"
            self.write_csv(
                input_dir / "part1.csv",
                SOURCE_HEADER,
                [["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"]],
            )

            result = self.run_cli("ingest", "csv-dir-to-vocab", input_dir, output_path)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())

    def test_grouped_build_exam_standard_defaults_to_seed_7(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            default_output = root / "default"
            explicit_output = root / "explicit"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(60))

            default_result = self.run_cli("build", "exam", "standard", vocab_path, default_output, "--title", "Grouped Standard")
            explicit_result = self.run_cli(
                "build",
                "exam",
                "standard",
                vocab_path,
                explicit_output,
                "--title",
                "Grouped Standard",
                "--seed",
                "7",
            )

            self.assertEqual(default_result.returncode, 0, default_result.stderr)
            self.assertEqual(explicit_result.returncode, 0, explicit_result.stderr)
            self.assertEqual(
                (default_output / "student_test.html").read_text(encoding="utf-8"),
                (explicit_output / "student_test.html").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (default_output / "answer_sheet.html").read_text(encoding="utf-8"),
                (explicit_output / "answer_sheet.html").read_text(encoding="utf-8"),
            )

    def test_grouped_build_exam_standard_accepts_seed_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            default_output = root / "default"
            override_output = root / "override"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(60))

            default_result = self.run_cli("build", "exam", "standard", vocab_path, default_output, "--title", "Grouped Standard")
            override_result = self.run_cli(
                "build",
                "exam",
                "standard",
                vocab_path,
                override_output,
                "--title",
                "Grouped Standard",
                "--seed",
                "19",
            )

            self.assertEqual(default_result.returncode, 0, default_result.stderr)
            self.assertEqual(override_result.returncode, 0, override_result.stderr)
            self.assertNotEqual(
                (default_output / "student_test.html").read_text(encoding="utf-8"),
                (override_output / "student_test.html").read_text(encoding="utf-8"),
            )

    def test_grouped_build_exam_relations_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "relations"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(30))

            result = self.run_cli("build", "exam", "relations", vocab_path, output_dir, "--title", "Grouped Relations")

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

    def test_grouped_build_worksheet_writing_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "writing"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(3))

            result = self.run_cli("build", "worksheet", "writing", vocab_path, output_dir, "--title", "Grouped Writing")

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


class LegacyCliCompatibilitySmokeTestCase(CliIntegrationTestCase):
    def test_cli_package_re_exports_build_parser(self) -> None:
        from vocab_test_generator.cli import build_parser

        parser = build_parser()

        self.assertEqual(parser.prog, "vocab-review")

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

    def test_watch_once_processes_inbox_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_root = root / "input"
            inbox = input_root / "inbox"
            inbox.mkdir(parents=True, exist_ok=True)
            raw_path = inbox / "lesson.txt"
            raw_path.write_text(
                "[Lesson 3]\n[1~4]\n1. win (이기다)\n2. lose (지다)\n3. draw (비기다)\n4. play (경기하다)\n",
                encoding="utf-8",
            )
            output_root = root / "output"

            result = self.run_cli("watch", input_root, "--once", "--no-pdf", "--output-root", output_root)

            self.assertEqual(result.returncode, 0, result.stderr)
            auto_dirs = list(output_root.glob("*-auto"))
            self.assertEqual(len(auto_dirs), 1)
            self.assertTrue((auto_dirs[0] / "lesson" / "standard" / "student_test.html").exists())
            self.assertTrue((auto_dirs[0] / "lesson" / "standard" / "student_test.md").exists())
            self.assertTrue((auto_dirs[0] / "lesson" / "standard" / "answer_sheet.md").exists())
            self.assertTrue((auto_dirs[0] / "lesson" / "writing" / "english_writing_test.md").exists())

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
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_legacy_vocab_to_html_removes_stale_markdown_sidecars(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "standard"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(30))

            grouped_result = self.run_cli("build", "exam", "standard", vocab_path, output_dir, "--title", "Grouped Standard")
            self.assertEqual(grouped_result.returncode, 0, grouped_result.stderr)
            self.assertTrue((output_dir / "student_test.md").exists())

            legacy_result = self.run_cli("vocab-to-html", vocab_path, output_dir, "--title", "Legacy Standard")

            self.assertEqual(legacy_result.returncode, 0, legacy_result.stderr)
            self.assertEqual(list(output_dir.glob("*.md")), [])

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
            self.assertEqual(list(output_dir.glob("*.md")), [])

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
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_legacy_vocab_to_writing_html_allows_header_only_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "empty.csv"
            output_dir = root / "writing"
            self.write_csv(vocab_path, VOCAB_HEADER, [])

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
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_legacy_vocab_to_writing_html_removes_stale_markdown_sidecars(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "writing"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(3))

            grouped_result = self.run_cli("build", "worksheet", "writing", vocab_path, output_dir, "--title", "Grouped Writing")
            self.assertEqual(grouped_result.returncode, 0, grouped_result.stderr)
            self.assertTrue((output_dir / "english_writing_test.md").exists())

            legacy_result = self.run_cli("vocab-to-writing-html", vocab_path, output_dir, "--title", "Legacy Writing")

            self.assertEqual(legacy_result.returncode, 0, legacy_result.stderr)
            self.assertEqual(list(output_dir.glob("*.md")), [])


if __name__ == "__main__":
    unittest.main()
