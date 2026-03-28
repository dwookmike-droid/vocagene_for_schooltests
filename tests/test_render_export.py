from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from vocab_test_generator.render.export import write_html_bundle


class RenderExportTestCase(unittest.TestCase):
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
