from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from vocab_test_generator.render.artifacts import RenderedArtifact
from vocab_test_generator.render.export import write_artifact_bundle, write_html_bundle


class RenderExportTestCase(unittest.TestCase):
    def test_write_artifact_bundle_writes_html_and_markdown_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_dir = Path(tmp_dir) / "out"

            write_artifact_bundle(
                output_dir,
                [
                    RenderedArtifact(
                        basename="student_test",
                        kind="exam_paper",
                        html="<h1>Student</h1>",
                        markdown="# Student\n",
                    ),
                    RenderedArtifact(
                        basename="answer_sheet",
                        kind="answer_key",
                        html="<h1>Answers</h1>",
                        markdown="# Answers\n",
                    ),
                ],
            )

            self.assertEqual((output_dir / "student_test.html").read_text(encoding="utf-8"), "<h1>Student</h1>")
            self.assertEqual((output_dir / "student_test.md").read_text(encoding="utf-8"), "# Student\n")
            self.assertEqual((output_dir / "answer_sheet.html").read_text(encoding="utf-8"), "<h1>Answers</h1>")
            self.assertEqual((output_dir / "answer_sheet.md").read_text(encoding="utf-8"), "# Answers\n")

    def test_write_artifact_bundle_rolls_back_html_and_markdown_if_replace_fails_mid_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_dir = (Path(tmp_dir) / "out").resolve()
            output_dir.mkdir(parents=True, exist_ok=True)
            (output_dir / "student_test.html").write_text("old-student-html", encoding="utf-8")
            (output_dir / "student_test.md").write_text("old-student-md", encoding="utf-8")
            (output_dir / "answer_sheet.html").write_text("old-answer-html", encoding="utf-8")
            (output_dir / "answer_sheet.md").write_text("old-answer-md", encoding="utf-8")
            failure_injected = False

            def flaky_replace(path: Path, target: Path) -> None:
                nonlocal failure_injected
                if path.name == "answer_sheet.md" and target == output_dir / "answer_sheet.md":
                    if failure_injected:
                        path.replace(target)
                        return
                    failure_injected = True
                    raise OSError("replace failed")
                path.replace(target)

            with patch("vocab_test_generator.render.export._replace_path", side_effect=flaky_replace):
                with self.assertRaisesRegex(OSError, "replace failed"):
                    write_artifact_bundle(
                        output_dir,
                        [
                            RenderedArtifact(
                                basename="student_test",
                                kind="exam_paper",
                                html="new-student-html",
                                markdown="new-student-md",
                            ),
                            RenderedArtifact(
                                basename="answer_sheet",
                                kind="answer_key",
                                html="new-answer-html",
                                markdown="new-answer-md",
                            ),
                        ],
                    )

            self.assertEqual((output_dir / "student_test.html").read_text(encoding="utf-8"), "old-student-html")
            self.assertEqual((output_dir / "student_test.md").read_text(encoding="utf-8"), "old-student-md")
            self.assertEqual((output_dir / "answer_sheet.html").read_text(encoding="utf-8"), "old-answer-html")
            self.assertEqual((output_dir / "answer_sheet.md").read_text(encoding="utf-8"), "old-answer-md")

    def test_write_html_bundle_rolls_back_if_replace_fails_mid_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_dir = (Path(tmp_dir) / "out").resolve()
            output_dir.mkdir(parents=True, exist_ok=True)
            (output_dir / "first.html").write_text("old-first", encoding="utf-8")
            (output_dir / "second.html").write_text("old-second", encoding="utf-8")
            failure_injected = False

            def flaky_replace(path: Path, target: Path) -> None:
                nonlocal failure_injected
                if path.name == "second.html" and target == output_dir / "second.html":
                    if failure_injected:
                        path.replace(target)
                        return
                    failure_injected = True
                    raise OSError("replace failed")
                path.replace(target)

            with patch("vocab_test_generator.render.export._replace_path", side_effect=flaky_replace):
                with self.assertRaisesRegex(OSError, "replace failed"):
                    write_html_bundle(
                        output_dir,
                        [
                            ("first.html", "new-first"),
                            ("second.html", "new-second"),
                        ],
                    )

            self.assertEqual((output_dir / "first.html").read_text(encoding="utf-8"), "old-first")
            self.assertEqual((output_dir / "second.html").read_text(encoding="utf-8"), "old-second")


if __name__ == "__main__":
    unittest.main()
