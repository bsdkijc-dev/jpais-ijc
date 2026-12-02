"""ChunkedExporter streaming records in 500-item chunks with incremental SHA-256."""

import hashlib
import json
from pathlib import Path
import shutil
from typing import Any, Dict, Iterable, List


class ChunkedExporter:
    """Streams JSONL in chunks, checks disk headroom >= 5x, and computes SHA-256."""

    def __init__(self, chunk_size: int = 500, min_disk_multiplier: int = 5) -> None:
        self.chunk_size = chunk_size
        self.min_disk_multiplier = min_disk_multiplier

    def check_disk_headroom(self, target_dir: Path, estimated_bytes: int) -> None:
        target_dir.mkdir(parents=True, exist_ok=True)
        usage = shutil.disk_usage(target_dir)
        required = estimated_bytes * self.min_disk_multiplier
        if usage.free < required:
            raise OSError(
                f"Insufficient disk space in {target_dir}: free={usage.free} bytes, required={required} bytes (5x)."
            )

    def write_jsonl_stream(self, output_path: Path, records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        hasher = hashlib.sha256()
        total_bytes = 0
        total_records = 0
        buffer: List[str] = []

        with output_path.open("wb") as fh:
            for rec in records:
                line = json.dumps(rec, ensure_ascii=False) + "\n"
                buffer.append(line)
                total_records += 1
                if len(buffer) >= self.chunk_size:
                    chunk_bytes = "".join(buffer).encode("utf-8")
                    fh.write(chunk_bytes)
                    hasher.update(chunk_bytes)
                    total_bytes += len(chunk_bytes)
                    buffer.clear()
            if buffer:
                chunk_bytes = "".join(buffer).encode("utf-8")
                fh.write(chunk_bytes)
                hasher.update(chunk_bytes)
                total_bytes += len(chunk_bytes)
                buffer.clear()

        return {
            "path": str(output_path),
            "sha256": hasher.hexdigest(),
            "bytes": total_bytes,
            "records": total_records,
        }
