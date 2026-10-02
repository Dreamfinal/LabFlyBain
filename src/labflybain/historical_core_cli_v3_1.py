from __future__ import annotations

import argparse
import json
from pathlib import Path

from .common import repo_root
from .historical_core_v3_1 import (
    CONFIG_PATH,
    build_dataset,
    load_config,
    validate_dataset,
)


def _manifest_path() -> Path:
    return (
        repo_root()
        / "experiments"
        / "LAB-001-market-loom"
        / "manifests"
        / "historical-core-v3-1-dataset.json"
    )


def _print(value: object) -> None:
    print(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False))


def cmd_status(_: argparse.Namespace) -> int:
    config = load_config()
    manifest = _manifest_path()
    payload = {
        "protocol_version": config["protocol_version"],
        "config_path": str(CONFIG_PATH.relative_to(repo_root())),
        "dataset_manifest": {
            "path": str(manifest.relative_to(repo_root())),
            "exists": manifest.exists(),
        },
        "windows": config["windows"],
        "training_or_benchmark_command_available": False,
    }
    _print(payload)
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    payload = build_dataset(timeout=int(args.timeout))
    report = validate_dataset(payload)
    _print({"dataset": payload["expected"], "integrity": report})
    if not report["valid"]:
        raise SystemExit("historical core dataset integrity failed")
    return 0


def cmd_check(_: argparse.Namespace) -> int:
    path = _manifest_path()
    if not path.exists():
        raise SystemExit(f"missing dataset manifest: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    report = validate_dataset(payload)
    _print(report)
    if not report["valid"]:
        raise SystemExit("historical core dataset integrity failed")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "LAB-001 Protocol v3.1 historical-core S20 data CLI. "
            "No model training, tuning, or benchmark commands."
        )
    )
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status")
    status.set_defaults(func=cmd_status)

    build = sub.add_parser("build-dataset")
    build.add_argument("--timeout", type=int, default=60)
    build.set_defaults(func=cmd_build)

    check = sub.add_parser("check-dataset")
    check.set_defaults(func=cmd_check)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
