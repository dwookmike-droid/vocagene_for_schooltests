from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from ...automation.auto_ingest import run_watch_loop


def run(args: Namespace) -> int:
    return run_with_paths(
        args.input_root,
        args.output_root,
        once=args.once,
        enable_pdf=args.enable_pdf,
        poll_interval=args.poll_interval,
    )


def run_with_paths(
    input_root: Path,
    output_root: Path,
    *,
    once: bool,
    enable_pdf: bool,
    poll_interval: float,
) -> int:
    run_watch_loop(
        input_root,
        output_root,
        once=once,
        enable_pdf=enable_pdf,
        poll_interval=poll_interval,
    )
    return 0
