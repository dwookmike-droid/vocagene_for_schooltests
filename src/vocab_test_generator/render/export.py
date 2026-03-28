from __future__ import annotations

import shutil
import tempfile
from pathlib import Path


def write_html(html: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")


def _replace_path(source: Path, target: Path) -> None:
    source.replace(target)


def write_html_bundle(output_dir: Path, files: list[tuple[str, str]]) -> None:
    output_dir = output_dir.resolve()
    output_dir.parent.mkdir(parents=True, exist_ok=True)

    staging_root = Path(tempfile.mkdtemp(prefix=f"{output_dir.name}-staging-", dir=output_dir.parent))
    rollback_pairs: list[tuple[Path, Path]] = []
    moved_targets: list[Path] = []

    try:
        for filename, html in files:
            staged_path = staging_root / filename
            staged_path.parent.mkdir(parents=True, exist_ok=True)
            staged_path.write_text(html, encoding="utf-8")

        output_dir.mkdir(parents=True, exist_ok=True)
        backup_dir = staging_root / "__backup__"
        backup_dir.mkdir(exist_ok=True)

        for filename, _ in files:
            target_path = output_dir / filename
            if target_path.exists():
                backup_path = backup_dir / filename
                backup_path.parent.mkdir(parents=True, exist_ok=True)
                _replace_path(target_path, backup_path)
                rollback_pairs.append((backup_path, target_path))

        for filename, _ in files:
            staged_path = staging_root / filename
            target_path = output_dir / filename
            _replace_path(staged_path, target_path)
            moved_targets.append(target_path)
    except Exception:
        for moved_target in moved_targets:
            if moved_target.exists():
                moved_target.unlink()
        for backup_path, target_path in reversed(rollback_pairs):
            if backup_path.exists():
                _replace_path(backup_path, target_path)
        raise
    finally:
        shutil.rmtree(staging_root, ignore_errors=True)


__all__ = ["_replace_path", "write_html", "write_html_bundle"]
