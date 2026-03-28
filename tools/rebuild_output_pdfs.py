from __future__ import annotations

import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = PROJECT_ROOT / "output"
PDF_ROOT = OUTPUT_ROOT / "PDFs"
HTML_TO_PDF = Path("/Users/mikekangmoltbot/.agents/skills/html-to-pdf/scripts/html-to-pdf.js")


def iter_html_files() -> list[Path]:
    html_files: list[Path] = []
    for path in OUTPUT_ROOT.rglob("*.html"):
        relative = path.relative_to(OUTPUT_ROOT)
        if relative.parts[0] in {"PDFs", "reference"}:
            continue
        html_files.append(path)
    return sorted(html_files)


def pdf_path_for(html_path: Path) -> Path:
    relative = html_path.relative_to(OUTPUT_ROOT).with_suffix(".pdf")
    return PDF_ROOT / relative


def main() -> int:
    html_files = iter_html_files()
    for html_path in html_files:
        pdf_path = pdf_path_for(html_path)
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["node", str(HTML_TO_PDF), str(html_path), str(pdf_path)],
            check=True,
        )
    print(f"Rebuilt PDFs: {len(html_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
