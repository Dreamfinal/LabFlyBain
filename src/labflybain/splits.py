from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .common import sha256_file, write_json_atomic


def parse_z(value: str) -> datetime:
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    return datetime.fromisoformat(normalized).astimezone(timezone.utc)


def split_name(timestamp_utc: datetime, split_config: dict[str, list[str]]) -> str | None:
    ts = timestamp_utc.astimezone(timezone.utc)
    for name in ("development", "tuning", "holdout"):
        start_s, end_s = split_config[name]
        if parse_z(start_s) <= ts < parse_z(end_s):
            return name
    return None


def validate_split_config(split_config: dict[str, list[str]]) -> None:
    ordered = []
    for name in ("development", "tuning", "holdout"):
        start_s, end_s = split_config[name]
        start, end = parse_z(start_s), parse_z(end_s)
        if not start < end:
            raise ValueError(f"invalid split bounds for {name}")
        ordered.append((name, start, end))
    for left, right in zip(ordered, ordered[1:]):
        if left[2] != right[1]:
            raise ValueError(f"split gap/overlap between {left[0]} and {right[0]}")


def write_split_manifest(
    path: Path,
    split_config: dict[str, list[str]],
    feature_files: dict[str, list[Path]],
    event_files: dict[str, list[Path]],
) -> None:
    validate_split_config(split_config)
    manifest: dict[str, Any] = {"schema_version": 1, "splits": {}}
    for name in ("development", "tuning", "holdout"):
        manifest["splits"][name] = {
            "bounds_utc": split_config[name],
            "feature_files": [
                {"path": str(file), "sha256": sha256_file(file), "byte_size": file.stat().st_size}
                for file in sorted(feature_files.get(name, []))
            ],
            "event_files": [
                {"path": str(file), "sha256": sha256_file(file), "byte_size": file.stat().st_size}
                for file in sorted(event_files.get(name, []))
            ],
        }
    write_json_atomic(path, manifest)
