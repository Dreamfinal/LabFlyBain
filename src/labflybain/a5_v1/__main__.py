"""S20 CLI: pin check, data build, independent validation, byte comparison."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .dataset import build, file_pin, seal, verify_protocol
from .validator import validate_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("verify-protocol")
    for command in ("build", "validate"):
        commands.add_parser(command).add_argument("destination", type=Path)
    compare = commands.add_parser("compare")
    compare.add_argument("first", type=Path)
    compare.add_argument("second", type=Path)
    args = parser.parse_args()
    if args.command == "verify-protocol":
        result = verify_protocol(args.repo)
    elif args.command == "build":
        build(args.repo, args.destination)
        result = seal(args.repo, args.destination)
    elif args.command == "validate":
        result = validate_dataset(args.repo, args.destination)
    else:
        first = {p.relative_to(args.first).as_posix(): file_pin(p) for p in args.first.rglob("*") if p.is_file()}
        second = {p.relative_to(args.second).as_posix(): file_pin(p) for p in args.second.rglob("*") if p.is_file()}
        if not first or first != second:
            raise ValueError("deterministic regeneration mismatch")
        result = {"status": "PASS", "file_count": len(first), "exact_regeneration": True}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
