from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .common import repo_root, write_json_atomic
from .config import load_frozen_config_v3, load_implementation_config_v3
from .hn_v3 import HackerNewsClientV3, HNFirstObservedStoreV3, sanitize_hn_item
from .poc_pipeline_v3 import (
    build_reference_bundles_v3,
    check_local_integrity_v3,
    check_shakedown_v3,
    freeze_collection_epoch_v3,
    materialize_raw_features_v3,
    parse_utc,
    protocol_pin_report_v3,
)
from .poc_v2 import floor_to_minutes
from .stream_v3 import load_gdelt_v3_records, make_tick_range


def _paths() -> tuple[Path, Path, dict, dict]:
    root = repo_root()
    exp = root / "experiments" / "LAB-001-market-loom"
    config = load_frozen_config_v3()
    implementation = load_implementation_config_v3()
    return root, exp, config, implementation


def _hn_store_path(root: Path, implementation: dict) -> Path:
    return root / implementation["paths"]["hn_store"]


def _hn_client(args: argparse.Namespace) -> HackerNewsClientV3:
    return HackerNewsClientV3(timeout=int(getattr(args, "timeout", 30)))


def _json_print(value: object) -> None:
    print(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False))


def cmd_status(_: argparse.Namespace) -> int:
    root, exp, config, implementation = _paths()
    hn_path = _hn_store_path(root, implementation)
    hn = {
        "path": str(hn_path.relative_to(root)),
        "exists": hn_path.exists(),
        "initialized": False,
        "cursor": None,
        "items": 0,
        "polls": 0,
        "holes": {"pending": 0, "resolved": 0, "expired": 0},
    }
    if hn_path.exists():
        with HNFirstObservedStoreV3(hn_path) as store:
            hn.update(
                {
                    "initialized": store.is_initialized(),
                    "cursor": store.cursor(),
                    "items": store.item_count(),
                    "polls": store.poll_count(),
                    "holes": store.hole_counts(),
                }
            )
    epoch = exp / "manifests" / "collection_epoch_v3.json"
    payload = {
        "protocol_version": config["protocol_version"],
        "state_expected": "S20_EXPERIMENT_LOCKED",
        "implementation_decision": implementation["decision"],
        "protocol_pins": protocol_pin_report_v3(),
        "hn": hn,
        "collection_epoch": {
            "path": str(epoch.relative_to(root)),
            "exists": epoch.exists(),
        },
        "s20_commands": list(implementation["s20_cli_commands"]),
        "training_or_benchmark_command_available": False,
    }
    _json_print(payload)
    return 0


def cmd_probe_hn(args: argparse.Namespace) -> int:
    client = _hn_client(args)
    observed = datetime.now(timezone.utc)
    maxitem = client.maxitem()
    item = client.item(maxitem)
    if item is None:
        payload = {
            "maxitem": maxitem,
            "item_status": "null",
            "persisted": False,
        }
    else:
        sanitized = sanitize_hn_item(
            item,
            first_observed_at_utc=observed,
        )
        payload = {
            "maxitem": maxitem,
            "item_status": "available",
            "sanitized_keys": sorted(sanitized),
            "item_type": sanitized["item_type"],
            "persisted": False,
            "prohibited_fields_persisted": False,
        }
    _json_print(payload)
    return 0


def cmd_hn_init(args: argparse.Namespace) -> int:
    root, _, _, implementation = _paths()
    client = _hn_client(args)
    maxitem = client.maxitem()
    path = _hn_store_path(root, implementation)
    with HNFirstObservedStoreV3(path) as store:
        result = store.initialize_cursor(maxitem)
    _json_print(result)
    return 0


def cmd_hn_poll_once(args: argparse.Namespace) -> int:
    root, _, _, implementation = _paths()
    path = _hn_store_path(root, implementation)
    client = _hn_client(args)
    with HNFirstObservedStoreV3(path) as store:
        result = store.poll_once(client)
    _json_print(result.as_dict())
    return 0


def _fetch_gdelt_window(
    *,
    start: datetime,
    end: datetime,
    fetch_missing: bool,
    timeout: int,
) -> dict[str, object]:
    root, _, config, implementation = _paths()
    ticks = make_tick_range(start, end)
    records, manifest = load_gdelt_v3_records(
        cache_dir=root / implementation["paths"]["gdelt_cache"],
        tickers=config["universe"]["tickers"],
        ticks=ticks,
        fetch_missing=fetch_missing,
        timeout=timeout,
    )
    missing = [
        item for item in manifest if str(item.get("status")) != "available"
    ]
    return {
        "start_utc": start.isoformat(),
        "end_exclusive_utc": end.isoformat(),
        "ticks": len(ticks),
        "records": len(records),
        "available_bins": len(manifest) - len(missing),
        "missing_bins": len(missing),
        "missing_statuses": missing[:20],
        "fetch_missing": fetch_missing,
    }


def cmd_fetch_gdelt_window(args: argparse.Namespace) -> int:
    start = parse_utc(args.start)
    end = parse_utc(args.end)
    payload = _fetch_gdelt_window(
        start=start,
        end=end,
        fetch_missing=bool(args.fetch_missing),
        timeout=int(args.timeout),
    )
    _json_print(payload)
    return 0


def cmd_collect_loop(args: argparse.Namespace) -> int:
    root, _, _, implementation = _paths()
    path = _hn_store_path(root, implementation)
    client = _hn_client(args)
    poll_seconds = int(args.poll_seconds)
    if poll_seconds <= 0 or poll_seconds > 60:
        raise SystemExit("--poll-seconds must be between 1 and 60")
    duration_minutes = int(args.duration_minutes)
    if duration_minutes <= 0:
        raise SystemExit("--duration-minutes must be positive")

    with HNFirstObservedStoreV3(path) as store:
        if not store.is_initialized():
            raise SystemExit("HN store is not initialized; run hn-init first")

    started = datetime.now(timezone.utc)
    deadline = time.monotonic() + duration_minutes * 60
    next_gdelt = 0.0
    polls = 0
    gdelt_refreshes = 0
    while True:
        now_monotonic = time.monotonic()
        if now_monotonic >= deadline:
            break

        with HNFirstObservedStoreV3(path) as store:
            result = store.poll_once(client)
        polls += 1
        print(
            json.dumps({"hn_poll": result.as_dict()}, sort_keys=True),
            flush=True,
        )

        if now_monotonic >= next_gdelt:
            now = datetime.now(timezone.utc)
            latest_tick = floor_to_minutes(now, 15)
            window_start = latest_tick - timedelta(minutes=120)
            window_end = latest_tick + timedelta(minutes=15)
            gdelt = _fetch_gdelt_window(
                start=window_start,
                end=window_end,
                fetch_missing=True,
                timeout=int(args.timeout),
            )
            gdelt_refreshes += 1
            print(
                json.dumps({"gdelt_refresh": gdelt}, sort_keys=True),
                flush=True,
            )
            next_gdelt = now_monotonic + 15 * 60

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(float(poll_seconds), remaining))

    ended = datetime.now(timezone.utc)
    _json_print(
        {
            "status": "complete",
            "foreground_only": True,
            "start_utc": started.isoformat(),
            "end_utc": ended.isoformat(),
            "duration_minutes_requested": duration_minutes,
            "hn_polls": polls,
            "gdelt_refreshes": gdelt_refreshes,
        }
    )
    return 0


def cmd_build_raw_features(args: argparse.Namespace) -> int:
    root, _, _, implementation = _paths()
    start = parse_utc(args.start)
    end = parse_utc(args.end)
    label = args.label or (
        f"{start.strftime('%Y%m%dT%H%M%SZ')}-"
        f"{end.strftime('%Y%m%dT%H%M%SZ')}"
    )
    output_root = (
        root / implementation["paths"]["interim_root"] / "features" / label
    )
    payload = materialize_raw_features_v3(
        start_utc=start,
        end_exclusive_utc=end,
        output_root=output_root,
        fetch_gdelt_missing=bool(args.fetch_gdelt_missing),
        gdelt_timeout=int(args.timeout),
    )
    _json_print(payload)
    return 0


def _load_epoch(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"missing collection epoch: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def cmd_build_reference_bundles(args: argparse.Namespace) -> int:
    root, exp, _, implementation = _paths()
    epoch_path = (
        Path(args.epoch)
        if args.epoch
        else exp / "manifests" / "collection_epoch_v3.json"
    )
    if not epoch_path.is_absolute():
        epoch_path = root / epoch_path
    epoch = _load_epoch(epoch_path)
    output_root = (
        root / implementation["paths"]["processed_root"] / "reference"
    )
    payload = build_reference_bundles_v3(
        t0_utc=parse_utc(str(epoch["t0_utc"])),
        output_root=output_root,
        fetch_gdelt_missing=bool(args.fetch_gdelt_missing),
        gdelt_timeout=int(args.timeout),
    )
    _json_print(payload)
    return 0


def cmd_check_integrity(_: argparse.Namespace) -> int:
    payload = check_local_integrity_v3()
    _json_print(payload)
    if not payload["valid"]:
        raise SystemExit("Protocol v3 local integrity check failed")
    return 0


def cmd_check_shakedown(args: argparse.Namespace) -> int:
    root, _, _, implementation = _paths()
    start = parse_utc(args.start)
    end = parse_utc(args.end)
    if args.fetch_gdelt_missing:
        _fetch_gdelt_window(
            start=start,
            end=end,
            fetch_missing=True,
            timeout=int(args.timeout),
        )
    payload = check_shakedown_v3(
        start_utc=start,
        end_utc=end,
        build_feature_diagnostic=not bool(args.skip_feature_diagnostic),
    )
    output = (
        Path(args.output)
        if args.output
        else root
        / implementation["paths"]["local_artifacts"]
        / "shakedown-report.json"
    )
    if not output.is_absolute():
        output = root / output
    write_json_atomic(output, payload)
    payload["output"] = (
        str(output.relative_to(root))
        if output.is_relative_to(root)
        else str(output)
    )
    _json_print(payload)
    if not payload["passes"]:
        raise SystemExit("Protocol v3 shakedown gate failed")
    return 0


def _require_clean_d037_checkpoint(root: Path) -> None:
    decisions = (root / "DECISIONS.md").read_text(encoding="utf-8")
    if "## D-037" not in decisions:
        raise SystemExit("D-037 implementation checkpoint is not recorded")
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    if result.stdout.strip():
        raise SystemExit(
            "freeze-epoch requires a clean committed D-037 working tree"
        )


def cmd_freeze_epoch(args: argparse.Namespace) -> int:
    root, exp, _, implementation = _paths()
    _require_clean_d037_checkpoint(root)
    report_path = (
        Path(args.shakedown_report)
        if args.shakedown_report
        else root
        / implementation["paths"]["local_artifacts"]
        / "shakedown-report.json"
    )
    if not report_path.is_absolute():
        report_path = root / report_path
    if not report_path.exists():
        raise SystemExit(f"missing passing shakedown report: {report_path}")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    output = exp / "manifests" / "collection_epoch_v3.json"
    payload = freeze_collection_epoch_v3(
        shakedown_report=report,
        output_path=output,
    )
    _json_print(payload)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "LAB-001 Protocol v3 S20 collection/integrity CLI. "
            "No training, tuning, benchmark, or holdout-performance command exists."
        )
    )
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status")
    status.set_defaults(func=cmd_status)

    probe = sub.add_parser("probe-hn")
    probe.add_argument("--timeout", type=int, default=30)
    probe.set_defaults(func=cmd_probe_hn)

    init = sub.add_parser("hn-init")
    init.add_argument("--timeout", type=int, default=30)
    init.set_defaults(func=cmd_hn_init)

    poll = sub.add_parser("hn-poll-once")
    poll.add_argument("--timeout", type=int, default=30)
    poll.set_defaults(func=cmd_hn_poll_once)

    loop = sub.add_parser("collect-loop")
    loop.add_argument("--duration-minutes", type=int, required=True)
    loop.add_argument("--poll-seconds", type=int, default=45)
    loop.add_argument("--timeout", type=int, default=30)
    loop.set_defaults(func=cmd_collect_loop)

    gdelt = sub.add_parser("fetch-gdelt-window")
    gdelt.add_argument("--start", required=True)
    gdelt.add_argument("--end", required=True)
    gdelt.add_argument("--fetch-missing", action="store_true")
    gdelt.add_argument("--timeout", type=int, default=60)
    gdelt.set_defaults(func=cmd_fetch_gdelt_window)

    features = sub.add_parser("build-raw-features")
    features.add_argument("--start", required=True)
    features.add_argument("--end", required=True)
    features.add_argument("--label")
    features.add_argument("--fetch-gdelt-missing", action="store_true")
    features.add_argument("--timeout", type=int, default=60)
    features.set_defaults(func=cmd_build_raw_features)

    refs = sub.add_parser("build-reference-bundles")
    refs.add_argument("--epoch")
    refs.add_argument("--fetch-gdelt-missing", action="store_true")
    refs.add_argument("--timeout", type=int, default=60)
    refs.set_defaults(func=cmd_build_reference_bundles)

    integrity = sub.add_parser("check-integrity")
    integrity.set_defaults(func=cmd_check_integrity)

    shake = sub.add_parser("check-shakedown")
    shake.add_argument("--start", required=True)
    shake.add_argument("--end", required=True)
    shake.add_argument("--fetch-gdelt-missing", action="store_true")
    shake.add_argument("--skip-feature-diagnostic", action="store_true")
    shake.add_argument("--timeout", type=int, default=60)
    shake.add_argument("--output")
    shake.set_defaults(func=cmd_check_shakedown)

    epoch = sub.add_parser("freeze-epoch")
    epoch.add_argument("--shakedown-report")
    epoch.set_defaults(func=cmd_freeze_epoch)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
