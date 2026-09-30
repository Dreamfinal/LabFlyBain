from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from .common import sha256_file, write_json_atomic


def write_csv(path: Path, rows: Iterable[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def file_record(path: Path) -> dict[str, object]:
    return {
        "path": str(path),
        "byte_size": path.stat().st_size,
        "sha256": sha256_file(path),
    }


def write_manifest(path: Path, kind: str, records: list[dict]) -> None:
    write_json_atomic(path, {"schema_version": 1, "kind": kind, "records": records})
