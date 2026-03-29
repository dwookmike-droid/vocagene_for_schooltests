from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RenderedArtifact:
    basename: str
    kind: str
    html: str
    markdown: str

