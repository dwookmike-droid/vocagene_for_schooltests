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

            student_html = (output_dir / "student_test.html").read_text(encoding="utf-8")
            answer_html = (output_dir / "answer_sheet.html").read_text(encoding="utf-8")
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

            synonym_html = (output_dir / "synonym_test.html").read_text(encoding="utf-8")
            antonym_html = (output_dir / "antonym_test.html").read_text(encoding="utf-8")
            mixed_html = (output_dir / "mixed_relations_test.html").read_text(encoding="utf-8")
            synonym_answer_html = (output_dir / "synonym_answers.html").read_text(encoding="utf-8")
            antonym_answer_html = (output_dir / "antonym_answers.html").read_text(encoding="utf-8")
            mixed_answer_html = (output_dir / "mixed_relations_answers.html").read_text(encoding="utf-8")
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
            self.assertEqual([int(number) for number in re.findall(r"\b(\d+)\.\s", mixed_text)], list(range(1, 31)))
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

            practice_html = (output_dir / "korean_writing_practice.html").read_text(encoding="utf-8")
            test_html = (output_dir / "korean_writing_test.html").read_text(encoding="utf-8")
            practice_text = self.normalized_text(practice_html)
            test_text = self.normalized_text(test_html)

            self.assertIn("Grouped Writing 한글쓰기 연습버전", practice_html)
            self.assertEqual(re.findall(r"\b\d{3}\b", practice_text)[:3], ["001", "002", "003"])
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

    def test_grouped_build_worksheet_writing_zero_valid_entry_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            vocab_path = root / "invalid.csv"
            output_dir = root / "writing"
            rows = [
                ["", "", "", "syn-1", "ant-1", "example", "예문", "sample.csv"],
                ["", "", "", "syn-2", "ant-2", "example", "예문", "sample.csv"],
            ]
            self.write_csv(vocab_path, VOCAB_HEADER, rows)

            result = self.run_cli("build", "worksheet", "writing", vocab_path, output_dir, "--title", "Zero Valid")

            self.assertNotEqual(result.returncode, 0)
            self.assertRegex(result.stderr, re.compile(r"(valid entry|at least one)", re.IGNORECASE))
            self.assertEqual(list(output_dir.glob("*.html")), [])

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


if __name__ == "__main__":
    unittest.main()
