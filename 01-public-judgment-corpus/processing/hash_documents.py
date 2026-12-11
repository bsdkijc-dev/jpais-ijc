"""Reproducible SHA-256 document hashing utility."""

from __future__ import annotations

import hashlib
from pathlib import Path

CHUNK_SIZE = 65536


def compute_sha256(file_path: str | Path) -> str:
    """Compute lowercase hexadecimal SHA-256 digest for a file."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found for hashing: {path}")
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def hash_directory(directory: str | Path, pattern: str = "*.pdf") -> list[dict[str, object]]:
    """Compute SHA-256 digests and sizes for all matching files in a directory."""
    base = Path(directory)
    results: list[dict[str, object]] = []
    for path in sorted(base.rglob(pattern)):
        if path.is_file():
            results.append(
                {
                    "path": str(path),
                    "filename": path.name,
                    "file_size_bytes": path.stat().st_size,
                    "sha256": compute_sha256(path),
                }
            )
    return results
