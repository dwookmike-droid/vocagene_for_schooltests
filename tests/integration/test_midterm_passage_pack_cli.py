from __future__ import annotations

from pathlib import Path
import tempfile

from tests.midterm_fixture import create_midterm_fixture
from tests.integration import CliIntegrationTestCase


class MidtermPassagePackCliIntegrationTestCase(CliIntegrationTestCase):
    CLI_TIMEOUT_SECONDS = 60

    def test_build_delivery_midterm_passage_pack_creates_delivery_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            fixture = create_midterm_fixture(Path(tmp_dir) / "fixture")
            manifest_path = fixture.manifest_path
            output_root = Path(tmp_dir) / "delivery"

            result = self.run_cli(
                "build",
                "delivery",
                "midterm-passage-pack",
                "--manifest",
                manifest_path,
                "--output-root",
                output_root,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            delivery_root = output_root / "동대전고2-2026-1학기-중간고사-단어시험"
            self.assertTrue((delivery_root / "YBM-1과").exists())
            self.assertTrue((delivery_root / "YBM-1과" / "대표" / "한글쓰기-실전.html").exists())
            self.assertTrue((delivery_root / "시험범위.md").exists())
