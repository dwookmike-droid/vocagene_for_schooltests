from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ...delivery.midterm_manifest import DEFAULT_MANIFEST_PATH, load_midterm_manifest
from ...delivery.midterm_pack import build_midterm_passage_pack


DEFAULT_DELIVERY_OUTPUT_ROOT = Path("output/delivery")


def run(args: Namespace) -> int:
    manifest = load_midterm_manifest(args.manifest)
    build_midterm_passage_pack(manifest, output_root=args.output_root)
    return 0


__all__ = [
    "DEFAULT_DELIVERY_OUTPUT_ROOT",
    "DEFAULT_MANIFEST_PATH",
    "run",
]
