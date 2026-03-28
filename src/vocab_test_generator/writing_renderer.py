from __future__ import annotations

from pathlib import Path
from typing import List

from .builders.worksheets import build_writing_sheet_set
from .models import VocabEntry
from .render.export import write_html_bundle
from .render.html.writing_sheet import render_writing_sheet_html


def write_writing_sheet_set(entries: List[VocabEntry], title: str, output_dir: Path) -> None:
    worksheet_set = build_writing_sheet_set(entries, title)
    rendered_outputs = [
        (document.output_name, render_writing_sheet_html(document, entries))
        for document in worksheet_set.documents
    ]
    write_html_bundle(output_dir, rendered_outputs)
