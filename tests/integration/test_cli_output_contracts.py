from __future__ import annotations

from pathlib import Path
import re
import tempfile
import unittest

from tests.integration import CliIntegrationTestCase, REVIEW_HEADER, SOURCE_HEADER, VOCAB_HEADER


class CanonicalGroupedCliOutputContractsTestCase(CliIntegrationTestCase):
    def normalized_text(self, html: str) -> str:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()

    def assert_text_order(self, html: str, texts: list[str]) -> None:
        positions = [html.index(text) for text in texts]
        self.assertEqual(positions, sorted(positions))

    def extract_relation_source_ids(self, html: str) -> list[str]:
        prompts = re.findall(r'<div class="prompt">\d+\.\s*([^<]+)</div>', html)
        source_ids = []
        for prompt in prompts:
            match = re.search(r"(?:word|syn|ant)-(\d+)", prompt)
            if match:
                source_ids.append(match.group(1))
        return source_ids

    def test_grouped_raw_to_review_preserves_unparsable_lines_in_review_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            raw_path = root / "raw.txt"
            raw_path.write_text("[Lesson 3]\n[1~3]\n1. win (이기다)\nbroken line\n3. lose (지다)\n", encoding="utf-8")
            output_path = root / "review.csv"

            result = self.run_cli("ingest", "raw-to-review", raw_path, output_path)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.read_csv_rows(output_path)[0].keys(), dict.fromkeys(REVIEW_HEADER).keys())
            self.assertIn(
                {
                    "source_title": "Lesson 3",
                    "section_label": "1~3",
                    "item_no": "",
                    "word": "",
                    "meaning_ko": "",
                    "parse_status": "needs_review",
                    "issue_code": "unparsed_line",
                    "raw_line": "broken line",
                },
                self.read_csv_rows(output_path),
            )

    def test_grouped_raw_to_review_missing_input_path_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            output_path = root / "review.csv"

            result = self.run_cli("ingest", "raw-to-review", root / "missing.txt", output_path)

            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(result.stderr.strip())
            self.assertFalse(output_path.exists())

    def test_grouped_csv_dir_to_vocab_warns_on_gap_without_fail_on_gap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_dir = root / "csv"
            self.write_csv(
                input_dir / "part1.csv",
                SOURCE_HEADER,
                [["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"]],
            )
            self.write_csv(
                input_dir / "part2.csv",
                SOURCE_HEADER,
                [["3", "lose", "지다", "drop", "win", "lose games", "게임을 지다"]],
            )
            output_path = root / "vocab.csv"

            result = self.run_cli(
                "ingest",
                "csv-dir-to-vocab",
                input_dir,
                output_path,
                "--expected-start",
                "1",
                "--expected-end",
                "3",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("missing item numbers", result.stderr)
            self.assertTrue(output_path.exists())
            self.assertEqual([row["item_no"] for row in self.read_csv_rows(output_path)], ["1", "3"])

    def test_grouped_csv_dir_to_vocab_fail_on_gap_stops_without_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_dir = root / "csv"
            self.write_csv(
                input_dir / "part1.csv",
                SOURCE_HEADER,
                [["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"]],
            )
            self.write_csv(
                input_dir / "part2.csv",
                SOURCE_HEADER,
                [["3", "lose", "지다", "drop", "win", "lose games", "게임을 지다"]],
            )
            output_path = root / "vocab.csv"

            result = self.run_cli(
                "ingest",
                "csv-dir-to-vocab",
                input_dir,
                output_path,
                "--expected-start",
                "1",
                "--expected-end",
                "3",
                "--fail-on-gap",
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing item numbers", result.stderr)
            self.assertFalse(output_path.exists())

    def test_grouped_csv_dir_to_vocab_required_column_failure_stops_without_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_dir = root / "csv"
            self.write_csv(
                input_dir / "part1.csv",
                SOURCE_HEADER[:-1],
                [["1", "win", "이기다", "defeat", "lose", "win games"]],
            )
            output_path = root / "vocab.csv"

            result = self.run_cli("ingest", "csv-dir-to-vocab", input_dir, output_path)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing required columns", result.stderr)
            self.assertFalse(output_path.exists())

    def test_grouped_build_exam_standard_matches_current_output_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "standard"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(30))

            result = self.run_cli("build", "exam", "standard", vocab_path, output_dir, "--title", "Grouped Standard")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                sorted(path.name for path in output_dir.glob("*.html")),
                ["answer_sheet.html", "student_test.html"],
            )
            self.assertEqual(
                sorted(path.name for path in output_dir.glob("*.md")),
                ["answer_sheet.md", "student_test.md"],
            )

            student_html = (output_dir / "student_test.html").read_text(encoding="utf-8")
            answer_html = (output_dir / "answer_sheet.html").read_text(encoding="utf-8")
            student_markdown = (output_dir / "student_test.md").read_text(encoding="utf-8")
            answer_markdown = (output_dir / "answer_sheet.md").read_text(encoding="utf-8")
            student_text = self.normalized_text(student_html)

            self.assertIn("Grouped Standard 시험지", student_text)
            self.assertEqual(re.findall(r"Section \d+", student_text), ["Section 1", "Section 2", "Section 3"])
            self.assert_text_order(student_text, ["영어를 보고 뜻 쓰기", "뜻을 보고 영어 쓰기", "객관식 뜻 고르기"])
            self.assertEqual(re.findall(r"총 (\d+)문항", student_text), ["10", "10", "10"])
            self.assertEqual([int(number) for number in re.findall(r"\b(\d+)\.\s", student_text)], list(range(1, 31)))
            self.assertEqual(len(re.findall(r"\b[A-D]\.\s", student_text)), 40)
            self.assertEqual(
                len(re.findall(r"<tr><td>\d+</td><td>[^<]+</td><td>[^<]+</td></tr>", answer_html)),
                30,
            )
            self.assertIn("@media print", student_html)
            self.assertIn("Grouped Standard 정답지", answer_html)
            self.assertIn("@media print", answer_html)
            self.assertIn("- document_kind: exam_paper", student_markdown)
            self.assertIn("- variant: student_test", student_markdown)
            self.assertIn("## Section 1 | 영어를 보고 뜻 쓰기", student_markdown)
            self.assertIn("### Question 1", student_markdown)
            self.assertIn("- document_kind: answer_key", answer_markdown)
            self.assertIn("- variant: answer_sheet", answer_markdown)
            self.assertIn("## Answers", answer_markdown)
            self.assertIn("### 1", answer_markdown)

    def test_grouped_build_exam_standard_insufficient_input_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "small.csv"
            output_dir = root / "standard"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(2))

            result = self.run_cli("build", "exam", "standard", vocab_path, output_dir, "--title", "Too Small")

            self.assertNotEqual(result.returncode, 0)
            self.assertRegex(result.stderr, re.compile(r"Not enough .*entries", re.IGNORECASE))
            self.assertFalse((output_dir / "student_test.html").exists())
            self.assertFalse((output_dir / "answer_sheet.html").exists())
            self.assertFalse((output_dir / "student_test.md").exists())
            self.assertFalse((output_dir / "answer_sheet.md").exists())

    def test_grouped_build_exam_standard_missing_required_columns_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "invalid.csv"
            output_dir = root / "standard"
            self.write_csv(vocab_path, VOCAB_HEADER[:-1], [row[:-1] for row in self.make_vocab_rows(30)])

            result = self.run_cli("build", "exam", "standard", vocab_path, output_dir, "--title", "Missing Columns")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing required columns", result.stderr)
            self.assertFalse((output_dir / "student_test.html").exists())
            self.assertFalse((output_dir / "answer_sheet.html").exists())
            self.assertFalse((output_dir / "student_test.md").exists())
            self.assertFalse((output_dir / "answer_sheet.md").exists())

    def test_grouped_build_exam_standard_blank_source_file_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "blank_source.csv"
            output_dir = root / "standard"
            rows = self.make_vocab_rows(30)
            for row in rows:
                row[-1] = ""
            self.write_csv(vocab_path, VOCAB_HEADER, rows)

            result = self.run_cli("build", "exam", "standard", vocab_path, output_dir, "--title", "Blank Source")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("source_file", result.stderr)
            self.assertFalse((output_dir / "student_test.html").exists())
            self.assertFalse((output_dir / "answer_sheet.html").exists())
            self.assertFalse((output_dir / "student_test.md").exists())
            self.assertFalse((output_dir / "answer_sheet.md").exists())

    def test_grouped_build_exam_relations_matches_current_output_contract(self) -> None:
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

            synonym_html = (output_dir / "synonym_test.html").read_text(encoding="utf-8")
            antonym_html = (output_dir / "antonym_test.html").read_text(encoding="utf-8")
            mixed_html = (output_dir / "mixed_relations_test.html").read_text(encoding="utf-8")
            synonym_answer_html = (output_dir / "synonym_answers.html").read_text(encoding="utf-8")
            antonym_answer_html = (output_dir / "antonym_answers.html").read_text(encoding="utf-8")
            mixed_answer_html = (output_dir / "mixed_relations_answers.html").read_text(encoding="utf-8")
            synonym_markdown = (output_dir / "synonym_test.md").read_text(encoding="utf-8")
            mixed_markdown = (output_dir / "mixed_relations_test.md").read_text(encoding="utf-8")
            synonym_answer_markdown = (output_dir / "synonym_answers.md").read_text(encoding="utf-8")
            synonym_text = self.normalized_text(synonym_html)
            antonym_text = self.normalized_text(antonym_html)
            mixed_text = self.normalized_text(mixed_html)

            self.assertIn("Grouped Relations 동의어 시험 시험지", synonym_text)
            self.assertEqual(re.findall(r"Section \d+", synonym_text), ["Section 1", "Section 2"])
            self.assert_text_order(synonym_text, ["단어를 보고 동의어 쓰기", "동의어를 보고 원 단어 쓰기"])
            self.assertEqual(re.findall(r"총 (\d+)문항", synonym_text), ["15", "15"])
            self.assertEqual([int(number) for number in re.findall(r"\b(\d+)\.\s", synonym_text)], list(range(1, 31)))
            self.assertEqual(len(re.findall(r"\b[A-D]\.\s", synonym_text)), 0)
            self.assertIn("@media print", synonym_html)

            self.assertIn("Grouped Relations 반의어 시험 시험지", antonym_text)
            self.assertEqual(re.findall(r"Section \d+", antonym_text), ["Section 1", "Section 2"])
            self.assert_text_order(antonym_text, ["단어를 보고 반의어 쓰기", "반의어를 보고 원 단어 쓰기"])
            self.assertEqual(re.findall(r"총 (\d+)문항", antonym_text), ["15", "15"])
            self.assertEqual([int(number) for number in re.findall(r"\b(\d+)\.\s", antonym_text)], list(range(1, 31)))
            self.assertEqual(len(re.findall(r"\b[A-D]\.\s", antonym_text)), 0)
            self.assertIn("@media print", antonym_html)

            self.assertEqual(re.findall(r"Section \d+", mixed_text), ["Section 1", "Section 2", "Section 3", "Section 4"])
            self.assert_text_order(
                mixed_text,
                ["단어를 보고 동의어 쓰기", "단어를 보고 반의어 쓰기", "객관식 동의어 고르기", "객관식 반의어 고르기"],
            )
            self.assertEqual(re.findall(r"총 (\d+)문항", mixed_text), ["10", "10", "5", "5"])
            self.assertEqual(sorted(int(number) for number in re.findall(r"\b(\d+)\.\s", mixed_text)), list(range(1, 31)))
            self.assertEqual(len(re.findall(r"\b[A-D]\.\s", mixed_text)), 40)
            self.assertIn("@media print", mixed_html)

            self.assertIn("Grouped Relations 동의어 시험 정답지", synonym_answer_html)
            self.assertEqual(
                len(re.findall(r"<tr><td>\d+</td><td>[^<]+</td><td>[^<]+</td></tr>", synonym_answer_html)),
                30,
            )
            self.assertIn("@media print", synonym_answer_html)

            self.assertIn("Grouped Relations 반의어 시험 정답지", antonym_answer_html)
            self.assertEqual(
                len(re.findall(r"<tr><td>\d+</td><td>[^<]+</td><td>[^<]+</td></tr>", antonym_answer_html)),
                30,
            )
            self.assertIn("@media print", antonym_answer_html)

            self.assertIn("Grouped Relations 관계어 혼합 시험 정답지", mixed_answer_html)
            self.assertEqual(
                len(re.findall(r"<tr><td>\d+</td><td>[^<]+</td><td>[^<]+</td></tr>", mixed_answer_html)),
                30,
            )
            self.assertIn("@media print", mixed_answer_html)
            self.assertIn("- type: word_to_synonym", synonym_markdown)
            self.assertIn("- variant: synonym_test", synonym_markdown)
            self.assertIn("- type: synonym_choice", mixed_markdown)
            self.assertIn("- variant: mixed_relations_test", mixed_markdown)
            self.assertIn("- choices:", mixed_markdown)
            self.assertIn("- document_kind: answer_key", synonym_answer_markdown)

    def test_grouped_build_exam_relations_insufficient_input_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "small.csv"
            output_dir = root / "relations"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(2))

            result = self.run_cli(
                "build",
                "exam",
                "relations",
                vocab_path,
                output_dir,
                "--title",
                "Too Small",
                "--synonym-count",
                "2",
                "--antonym-count",
                "2",
                "--mixed-count",
                "3",
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertRegex(result.stderr, re.compile(r"Not enough .*entries", re.IGNORECASE))
            self.assertEqual(list(output_dir.glob("*.html")), [])
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_grouped_build_exam_relations_missing_required_columns_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "invalid.csv"
            output_dir = root / "relations"
            self.write_csv(vocab_path, VOCAB_HEADER[:-1], [row[:-1] for row in self.make_vocab_rows(30)])

            result = self.run_cli("build", "exam", "relations", vocab_path, output_dir, "--title", "Missing Columns")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing required columns", result.stderr)
            self.assertEqual(list(output_dir.glob("*.html")), [])
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_grouped_build_exam_relations_blank_source_file_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "blank_source.csv"
            output_dir = root / "relations"
            rows = self.make_vocab_rows(30)
            for row in rows:
                row[-1] = ""
            self.write_csv(vocab_path, VOCAB_HEADER, rows)

            result = self.run_cli("build", "exam", "relations", vocab_path, output_dir, "--title", "Blank Source")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("source_file", result.stderr)
            self.assertEqual(list(output_dir.glob("*.html")), [])
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_grouped_build_exam_relations_rerun_overwrites_same_filenames(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "relations"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(30))

            first_result = self.run_cli("build", "exam", "relations", vocab_path, output_dir, "--title", "First Title")
            self.assertEqual(first_result.returncode, 0, first_result.stderr)

            second_result = self.run_cli("build", "exam", "relations", vocab_path, output_dir, "--title", "Second Title")

            self.assertEqual(second_result.returncode, 0, second_result.stderr)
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
            self.assertIn("Second Title 동의어 시험 시험지", (output_dir / "synonym_test.html").read_text(encoding="utf-8"))
            self.assertNotIn("First Title 동의어 시험 시험지", (output_dir / "synonym_test.html").read_text(encoding="utf-8"))

    def test_grouped_build_exam_relations_reuses_sources_across_outputs_but_not_within_each_exam(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "vocab.csv"
            output_dir = root / "relations"
            self.write_csv(vocab_path, VOCAB_HEADER, self.make_vocab_rows(30))

            result = self.run_cli("build", "exam", "relations", vocab_path, output_dir, "--title", "Source Coverage")

            self.assertEqual(result.returncode, 0, result.stderr)

            synonym_ids = self.extract_relation_source_ids((output_dir / "synonym_test.html").read_text(encoding="utf-8"))
            antonym_ids = self.extract_relation_source_ids((output_dir / "antonym_test.html").read_text(encoding="utf-8"))
            mixed_ids = self.extract_relation_source_ids((output_dir / "mixed_relations_test.html").read_text(encoding="utf-8"))

            self.assertEqual(len(synonym_ids), len(set(synonym_ids)))
            self.assertEqual(len(antonym_ids), len(set(antonym_ids)))
            self.assertEqual(len(mixed_ids), len(set(mixed_ids)))
            self.assertTrue(set(synonym_ids) & set(antonym_ids))
            self.assertTrue(set(synonym_ids) & set(mixed_ids))
            self.assertTrue(set(antonym_ids) & set(mixed_ids))

    def test_grouped_build_worksheet_writing_matches_current_output_contract(self) -> None:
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
            self.assertEqual(
                sorted(path.name for path in output_dir.glob("*.md")),
                [
                    "english_writing_practice.md",
                    "english_writing_test.md",
                    "korean_writing_practice.md",
                    "korean_writing_test.md",
                ],
            )

            practice_html = (output_dir / "korean_writing_practice.html").read_text(encoding="utf-8")
            test_html = (output_dir / "korean_writing_test.html").read_text(encoding="utf-8")
            practice_markdown = (output_dir / "korean_writing_practice.md").read_text(encoding="utf-8")
            test_markdown = (output_dir / "korean_writing_test.md").read_text(encoding="utf-8")
            practice_text = self.normalized_text(practice_html)
            test_text = self.normalized_text(test_html)
            practice_numbers = re.findall(r"<div class=\"no\">(\d{3})</div>", practice_html)

            self.assertIn("Grouped Writing 한글쓰기 연습버전", practice_html)
            self.assertEqual(practice_numbers[:3], ["001", "002", "003"])
            self.assertIn("word-1", practice_text)
            self.assertIn("뜻-1", practice_text)
            self.assertIn("syn-1", practice_text)
            self.assertIn("ant-1", practice_text)
            self.assertEqual(len(re.findall(r"<div[^>]*>\s*뜻-\d+\s*</div>", practice_html)), 3)
            self.assertIn("@media print", practice_html)

            self.assertIn("Grouped Writing 한글쓰기 실전버전", test_html)
            self.assertIn("&nbsp;", test_html)
            self.assertEqual(len(re.findall(r"<div[^>]*>\s*&nbsp;\s*</div>", test_html)), 3)
            self.assertIn("@media print", test_html)
            self.assertIn("word-1", test_text)
            self.assertIn("- document_kind: writing_sheet", practice_markdown)
            self.assertIn("- variant: korean_writing_practice", practice_markdown)
            self.assertIn("- mode: practice", practice_markdown)
            self.assertIn("- hint:", practice_markdown)
            self.assertIn("- variant: korean_writing_test", test_markdown)
            self.assertIn("- mode: test", test_markdown)
            self.assertIn("- answer_line: true", test_markdown)

    def test_grouped_build_worksheet_writing_zero_valid_entry_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "invalid.csv"
            output_dir = root / "writing"
            self.write_csv(vocab_path, VOCAB_HEADER, [])

            result = self.run_cli("build", "worksheet", "writing", vocab_path, output_dir, "--title", "Zero Valid")

            self.assertNotEqual(result.returncode, 0)
            self.assertRegex(result.stderr, re.compile(r"(valid entry|at least one)", re.IGNORECASE))
            self.assertEqual(list(output_dir.glob("*.html")), [])
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_grouped_build_worksheet_writing_missing_required_columns_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "invalid.csv"
            output_dir = root / "writing"
            self.write_csv(vocab_path, VOCAB_HEADER[:-1], [row[:-1] for row in self.make_vocab_rows(3)])

            result = self.run_cli("build", "worksheet", "writing", vocab_path, output_dir, "--title", "Missing Columns")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing required columns", result.stderr)
            self.assertEqual(list(output_dir.glob("*.html")), [])
            self.assertEqual(list(output_dir.glob("*.md")), [])

    def test_grouped_build_worksheet_writing_blank_source_file_fails_without_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "blank_source.csv"
            output_dir = root / "writing"
            rows = self.make_vocab_rows(3)
            for row in rows:
                row[-1] = ""
            self.write_csv(vocab_path, VOCAB_HEADER, rows)

            result = self.run_cli("build", "worksheet", "writing", vocab_path, output_dir, "--title", "Blank Source")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("source_file", result.stderr)
            self.assertEqual(list(output_dir.glob("*.html")), [])
            self.assertEqual(list(output_dir.glob("*.md")), [])


if __name__ == "__main__":
    unittest.main()
