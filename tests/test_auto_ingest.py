from __future__ import annotations

import csv
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from vocab_test_generator.application.options import VOCAB_CSV_HEADER
from vocab_test_generator.automation.auto_ingest import _render_output_pdfs, process_inbox_once


SOURCE_HEADER = [
    "번호",
    "영어",
    "한글",
    "동의어",
    "반의어",
    "본문 속 문장 (영어)",
    "본문 문장 (한글)",
]


class AutoIngestTestCase(unittest.TestCase):
    def test_process_inbox_once_builds_outputs_from_normalized_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            self._write_csv(
                root / "input" / "inbox" / "lesson.csv",
                VOCAB_CSV_HEADER,
                [
                    ["1", "win", "이기다", "", "", "", "", "lesson.csv"],
                    ["2", "lose", "지다", "", "", "", "", "lesson.csv"],
                    ["3", "draw", "비기다", "", "", "", "", "lesson.csv"],
                    ["4", "play", "경기하다", "", "", "", "", "lesson.csv"],
                ],
            )

            results = process_inbox_once(root / "input", root / "output", enable_pdf=False)

            self.assertEqual([result.status for result in results], ["processed"])
            output_dir = root / "output" / f"{results[0].output_group}" / "lesson"
            self.assertTrue((output_dir / "standard" / "student_test.html").exists())
            self.assertTrue((output_dir / "standard" / "student_test.md").exists())
            self.assertTrue((output_dir / "writing" / "english_writing_test.html").exists())
            self.assertTrue((output_dir / "writing" / "english_writing_test.md").exists())
            self.assertFalse((output_dir / "relations").exists())
            self.assertTrue(any(path.name.endswith("lesson.csv") for path in (root / "input" / "archive").rglob("*")))

            manifest = json.loads((root / "input" / "state" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["records"][0]["status"], "processed")

    def test_process_inbox_once_routes_raw_with_parse_issues_to_review_queue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            raw_path = root / "input" / "inbox" / "broken.txt"
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path.write_text("[Lesson 3]\n[1~3]\n1. win (이기다)\nbroken line\n3. lose (지다)\n", encoding="utf-8")

            results = process_inbox_once(root / "input", root / "output", enable_pdf=False)

            self.assertEqual([result.status for result in results], ["queued_review"])
            review_dirs = list((root / "input" / "review_queue").iterdir())
            self.assertEqual(len(review_dirs), 1)
            self.assertTrue((review_dirs[0] / "broken.txt").exists())
            self.assertTrue((review_dirs[0] / "review.csv").exists())
            reason_text = (review_dirs[0] / "reason.txt").read_text(encoding="utf-8")
            self.assertIn("needs_review", reason_text)

    def test_process_inbox_once_builds_outputs_from_raw_text_when_parse_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            raw_path = root / "input" / "inbox" / "lesson.txt"
            raw_path.parent.mkdir(parents=True, exist_ok=True)
            raw_path.write_text(
                "[Lesson 3]\n[1~4]\n1. win (이기다)\n2. lose (지다)\n3. draw (비기다)\n4. play (경기하다)\n",
                encoding="utf-8",
            )

            results = process_inbox_once(root / "input", root / "output", enable_pdf=False)

            self.assertEqual([result.status for result in results], ["processed"])
            output_dir = root / "output" / f"{results[0].output_group}" / "lesson"
            self.assertTrue((output_dir / "normalized_vocab.csv").exists())
            self.assertTrue((output_dir / "standard" / "student_test.html").exists())
            self.assertTrue((output_dir / "standard" / "student_test.md").exists())
            self.assertTrue((output_dir / "writing" / "korean_writing_practice.html").exists())
            self.assertTrue((output_dir / "writing" / "korean_writing_practice.md").exists())
            self.assertFalse((output_dir / "relations").exists())

    def test_process_inbox_once_builds_outputs_from_source_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            self._write_csv(
                root / "input" / "inbox" / "source.csv",
                SOURCE_HEADER,
                [
                    ["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"],
                    ["2", "lose", "지다", "drop", "win", "lose games", "게임을 지다"],
                    ["3", "draw", "비기다", "tie", "dominate", "draw a match", "경기에서 비기다"],
                    ["4", "play", "경기하다", "compete", "rest", "play soccer", "축구 경기를 하다"],
                ],
            )

            results = process_inbox_once(root / "input", root / "output", enable_pdf=False)

            self.assertEqual([result.status for result in results], ["processed"])
            output_dir = root / "output" / f"{results[0].output_group}" / "source"
            self.assertTrue((output_dir / "relations" / "synonym_test.html").exists())
            self.assertTrue((output_dir / "relations" / "synonym_test.md").exists())
            self.assertTrue((output_dir / "normalized_vocab.csv").exists())

    def test_render_output_pdfs_preserves_html_basenames_under_pdf_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            output_root = root / "output"
            output_dir = output_root / "2026-03-28-auto" / "lesson"
            standard_dir = output_dir / "standard"
            standard_dir.mkdir(parents=True, exist_ok=True)
            (standard_dir / "student_test.html").write_text("<h1>Student</h1>", encoding="utf-8")
            (standard_dir / "student_test.md").write_text("# Student\n", encoding="utf-8")
            (standard_dir / "answer_sheet.html").write_text("<h1>Answers</h1>", encoding="utf-8")
            fake_renderer = root / "html-to-pdf.js"
            fake_renderer.write_text("// fake renderer\n", encoding="utf-8")

            with patch("vocab_test_generator.automation.auto_ingest.PDF_RENDERER", fake_renderer):
                with patch("vocab_test_generator.automation.auto_ingest.subprocess.run") as run_mock:
                    _render_output_pdfs(output_dir, output_root)

            self.assertEqual(run_mock.call_count, 2)
            pdf_targets = [Path(call.args[0][3]) for call in run_mock.call_args_list]
            self.assertEqual(
                sorted(path.as_posix() for path in pdf_targets),
                sorted(
                    [
                        (output_root / "PDFs" / "2026-03-28-auto" / "lesson" / "standard" / "answer_sheet.pdf").as_posix(),
                        (output_root / "PDFs" / "2026-03-28-auto" / "lesson" / "standard" / "student_test.pdf").as_posix(),
                    ]
                ),
            )

    def test_process_inbox_once_cleans_generated_outputs_when_pdf_render_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            self._write_csv(
                root / "input" / "inbox" / "source.csv",
                SOURCE_HEADER,
                [
                    ["1", "win", "이기다", "defeat", "lose", "win games", "게임을 이기다"],
                    ["2", "lose", "지다", "drop", "win", "lose games", "게임을 지다"],
                    ["3", "draw", "비기다", "tie", "dominate", "draw a match", "경기에서 비기다"],
                    ["4", "play", "경기하다", "compete", "rest", "play soccer", "축구 경기를 하다"],
                ],
            )
            fake_renderer = root / "html-to-pdf.js"
            fake_renderer.write_text("// fake renderer\n", encoding="utf-8")

            side_effects = [
                None,
                subprocess.CalledProcessError(1, ["node", str(fake_renderer)]),
            ]

            with patch("vocab_test_generator.automation.auto_ingest.PDF_RENDERER", fake_renderer):
                with patch("vocab_test_generator.automation.auto_ingest.subprocess.run", side_effect=side_effects):
                    results = process_inbox_once(root / "input", root / "output", enable_pdf=True)

            self.assertEqual([result.status for result in results], ["failed"])
            self.assertEqual(list((root / "output").glob("*-auto")), [])
            failed_dirs = list((root / "input" / "failed").iterdir())
            self.assertEqual(len(failed_dirs), 1)
            self.assertTrue((failed_dirs[0] / "source.csv").exists())

    def _write_csv(self, path: Path, header: list[str], rows: list[list[str]]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)


if __name__ == "__main__":
    unittest.main()
