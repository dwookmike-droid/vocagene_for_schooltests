from __future__ import annotations

import csv
import os
from pathlib import Path
import subprocess
import sys
import unittest
from typing import Iterable, Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_PATH = PROJECT_ROOT / "src"

REVIEW_HEADER = [
    "source_title",
    "section_label",
    "item_no",
    "word",
    "meaning_ko",
    "parse_status",
    "issue_code",
    "raw_line",
]

SOURCE_HEADER = [
    "번호",
    "영어",
    "한글",
    "동의어",
    "반의어",
    "본문 속 문장 (영어)",
    "본문 문장 (한글)",
]

VOCAB_HEADER = [
    "item_no",
    "word",
    "meaning_ko",
    "synonym",
    "antonym",
    "example_en",
    "example_ko",
    "source_file",
]


class CliIntegrationTestCase(unittest.TestCase):
    maxDiff = None
    CLI_TIMEOUT_SECONDS = 10

    def run_cli(self, *args: object) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(SRC_PATH)
        try:
            return subprocess.run(
                [sys.executable, "-m", "vocab_test_generator.cli", *[str(arg) for arg in args]],
                cwd=PROJECT_ROOT,
                text=True,
                capture_output=True,
                env=env,
                timeout=self.CLI_TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired as error:
            self.fail(
                f"CLI timed out after {self.CLI_TIMEOUT_SECONDS}s: "
                f"{' '.join(str(arg) for arg in args)}\n"
                f"stdout: {error.stdout or ''}\n"
                f"stderr: {error.stderr or ''}"
            )

    def write_csv(
        self,
        path: Path,
        header: Sequence[str],
        rows: Iterable[Sequence[str]],
    ) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)

    def read_csv_rows(self, path: Path) -> list[dict[str, str]]:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))

    def make_vocab_rows(self, count: int, *, source_file: str = "sample.csv") -> list[list[str]]:
        return [
            [
                str(index),
                f"word-{index}",
                f"뜻-{index}",
                f"syn-{index}, syn2-{index}",
                f"ant-{index}",
                f"example sentence {index}",
                f"예문 {index}",
                source_file,
            ]
            for index in range(1, count + 1)
        ]
