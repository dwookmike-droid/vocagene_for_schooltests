from __future__ import annotations

from pathlib import Path
from typing import List

from .builders.worksheets import build_writing_sheet_set
from .models import VocabEntry
from .render import RenderedArtifact, write_artifact_bundle
from .render.export import write_legacy_html_bundle
from .render.markdown.writing_sheet import render_writing_sheet_markdown
from .render.html.writing_sheet import render_writing_sheet_html


def write_writing_sheet_set(entries: List[VocabEntry], title: str, output_dir: Path, *, include_markdown: bool = True) -> None:
    worksheet_set = build_writing_sheet_set(entries, title)
    if include_markdown:
        rendered_outputs = [
            RenderedArtifact(
                basename=Path(document.output_name).with_suffix("").name,
                kind="writing_sheet",
                html=render_writing_sheet_html(document),
                markdown=render_writing_sheet_markdown(
                    document,
                    variant=Path(document.output_name).with_suffix("").name,
                ),
            )
            for document in worksheet_set.documents
        ]
        write_artifact_bundle(output_dir, rendered_outputs)
    else:
        write_legacy_html_bundle(
            output_dir,
            [(document.output_name, render_writing_sheet_html(document)) for document in worksheet_set.documents],
        )
