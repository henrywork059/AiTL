"""Bounded read-only packaging of a trusted local training checkpoint."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from tempfile import SpooledTemporaryFile
from zipfile import ZIP_STORED, ZipFile

MAX_CHECKPOINT_BYTES = 200 * 1024 * 1024


def runtime_archive(checkpoint: Path, root: Path, manifest: dict):
    run_id = manifest["run_id"]
    if not re.fullmatch(r"train_[A-Za-z0-9_-]{1,64}", run_id):
        raise ValueError("Invalid run ID.")
    expected = root / run_id / "weights" / "best.pt"
    if checkpoint != expected or checkpoint.resolve() != expected or not checkpoint.is_file():
        raise ValueError("Checkpoint unavailable or outside the expected run directory.")
    archive = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode="w+b")
    try:
        with checkpoint.open("rb") as source, ZipFile(archive, "w", compression=ZIP_STORED) as bundle:
            before = os.fstat(source.fileno())
            if not 0 < before.st_size <= MAX_CHECKPOINT_BYTES:
                raise ValueError("Checkpoint size outside export limits.")
            digest = hashlib.sha256()
            size = 0
            with bundle.open("best.pt", "w") as target:
                while chunk := source.read(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_CHECKPOINT_BYTES:
                        raise ValueError("Checkpoint exceeds export limit.")
                    digest.update(chunk)
                    target.write(chunk)
            after = os.fstat(source.fileno())
            if size != before.st_size or before.st_mtime_ns != after.st_mtime_ns or before.st_size != after.st_size:
                raise ValueError("Checkpoint changed during export.")
            bundle.writestr("manifest.json", json.dumps({**manifest, "checkpoint": {
                "file": "best.pt", "sha256": digest.hexdigest(), "bytes": size,
            }}, ensure_ascii=False, allow_nan=False, indent=2))
        archive.seek(0)
        return archive
    except BaseException:
        archive.close()
        raise


def class_mapping(names):
    if isinstance(names, (list, tuple)):
        names = dict(enumerate(names))
    if not isinstance(names, dict) or not 0 < len(names) <= 1000:
        return None
    if any(type(key) is not int or key < 0 or not isinstance(value, str) or not 0 < len(value) <= 128
           for key, value in names.items()):
        return None
    return {str(key): value for key, value in sorted(names.items())}
