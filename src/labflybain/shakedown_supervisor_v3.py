from __future__ import annotations

import argparse
import json
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .common import repo_root, write_json_atomic
from .config import load_implementation_config_v3
from .hn_v3 import HackerNewsClientV3, HNFirstObservedStoreV3
from .poc_pipeline_v3 import check_shakedown_v3
from .poc_v2 import floor_to_minutes
from .stream_v3 import load_gdelt_v3_records, make_tick_range


STATE_FILENAME = "shakedown-state.json"
REPORT_FILENAME = "shakedown-report.json"
DEFAULT_POLL_SECONDS = 45
GDELT_REFRESH_SECONDS = 15 * 60
SHAKEDOWN_HOURS = 24


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


@dataclass(frozen=True)
class ShakedownStateV3:
    started_at_utc: datetime
    target_end_utc: datetime
    last_heartbeat_utc: datetime
    hn_poll_attempts: int
    hn_poll_errors: int
    gdelt_refresh_attempts: int
    gdelt_refresh_errors: int
    completed: bool
    passed: bool | None

    def as_dict(self) -> dict[str, object]:
        return {
            "schema_version": 1,
            "kind": "protocol_v3_shakedown_state",
            "started_at_utc": self.started_at_utc.isoformat(),
            "target_end_utc": self.target_end_utc.isoformat(),
            "last_heartbeat_utc": self.last_heartbeat_utc.isoformat(),
            "hn_poll_attempts": self.hn_poll_attempts,
            "hn_poll_errors": self.hn_poll_errors,
            "gdelt_refresh_attempts": self.gdelt_refresh_attempts,
            "gdelt_refresh_errors": self.gdelt_refresh_errors,
            "completed": self.completed,
            "passed": self.passed,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> "ShakedownStateV3":
        return cls(
            started_at_utc=_parse_utc(str(payload["started_at_utc"])),
            target_end_utc=_parse_utc(str(payload["target_end_utc"])),
            last_heartbeat_utc=_parse_utc(str(payload["last_heartbeat_utc"])),
            hn_poll_attempts=int(payload.get("hn_poll_attempts", 0)),
            hn_poll_errors=int(payload.get("hn_poll_errors", 0)),
            gdelt_refresh_attempts=int(payload.get("gdelt_refresh_attempts", 0)),
            gdelt_refresh_errors=int(payload.get("gdelt_refresh_errors", 0)),
            completed=bool(payload.get("completed", False)),
            passed=payload.get("passed")
            if payload.get("passed") is None
            else bool(payload.get("passed")),
        )


def _paths() -> tuple[Path, Path, Path, Path]:
    root = repo_root()
    implementation = load_implementation_config_v3()
    local_root = root / implementation["paths"]["local_artifacts"]
    local_root.mkdir(parents=True, exist_ok=True)
    hn_store = root / implementation["paths"]["hn_store"]
    gdelt_cache = root / implementation["paths"]["gdelt_cache"]
    return (
        root,
        local_root / STATE_FILENAME,
        local_root / REPORT_FILENAME,
        hn_store,
    )


def initialize_or_resume_state_v3(
    *,
    state_path: Path,
    hn_store_path: Path,
    now_utc: datetime | None = None,
) -> tuple[ShakedownStateV3, str]:
    if state_path.exists():
        payload = json.loads(state_path.read_text(encoding="utf-8"))
        return ShakedownStateV3.from_dict(payload), "resumed"

    if not hn_store_path.exists():
        raise RuntimeError("HN store is missing; run poc_cli_v3 hn-init first")

    with HNFirstObservedStoreV3(hn_store_path) as store:
        initialized_at = store.initialized_at()
        if not store.is_initialized() or initialized_at is None:
            raise RuntimeError("HN store is not initialized; run poc_cli_v3 hn-init first")

    started = initialized_at
    observed_now = (now_utc or _utc_now()).astimezone(timezone.utc)
    if observed_now < started:
        observed_now = started

    state = ShakedownStateV3(
        started_at_utc=started,
        target_end_utc=started + timedelta(hours=SHAKEDOWN_HOURS),
        last_heartbeat_utc=observed_now,
        hn_poll_attempts=0,
        hn_poll_errors=0,
        gdelt_refresh_attempts=0,
        gdelt_refresh_errors=0,
        completed=False,
        passed=None,
    )
    write_json_atomic(state_path, state.as_dict())
    return state, "initialized"


def shakedown_status_v3(
    *,
    state_path: Path,
    hn_store_path: Path,
    now_utc: datetime | None = None,
) -> dict[str, object]:
    now = (now_utc or _utc_now()).astimezone(timezone.utc)
    if not state_path.exists():
        initialized = False
        initialized_at = None
        cursor = None
        if hn_store_path.exists():
            with HNFirstObservedStoreV3(hn_store_path) as store:
                initialized = store.is_initialized()
                initialized_at = (
                    store.initialized_at().isoformat()
                    if store.initialized_at() is not None
                    else None
                )
                cursor = store.cursor()
        return {
            "state_exists": False,
            "hn_initialized": initialized,
            "hn_initialized_at_utc": initialized_at,
            "hn_cursor": cursor,
            "status": "not_started",
        }

    state = ShakedownStateV3.from_dict(
        json.loads(state_path.read_text(encoding="utf-8"))
    )
    elapsed = max(0.0, (now - state.started_at_utc).total_seconds())
    remaining = max(0.0, (state.target_end_utc - now).total_seconds())
    return {
        "state_exists": True,
        "status": (
            "complete_passed"
            if state.completed and state.passed is True
            else "complete_failed"
            if state.completed
            else "running_or_resumable"
        ),
        "started_at_utc": state.started_at_utc.isoformat(),
        "target_end_utc": state.target_end_utc.isoformat(),
        "last_heartbeat_utc": state.last_heartbeat_utc.isoformat(),
        "elapsed_seconds": elapsed,
        "remaining_seconds": remaining,
        "hn_poll_attempts": state.hn_poll_attempts,
        "hn_poll_errors": state.hn_poll_errors,
        "gdelt_refresh_attempts": state.gdelt_refresh_attempts,
        "gdelt_refresh_errors": state.gdelt_refresh_errors,
        "completed": state.completed,
        "passed": state.passed,
    }


def _fetch_recent_gdelt(
    *,
    timeout: int,
) -> dict[str, object]:
    root = repo_root()
    implementation = load_implementation_config_v3()
    now = _utc_now()
    latest_tick = floor_to_minutes(now, 15)
    start = latest_tick - timedelta(minutes=120)
    end = latest_tick + timedelta(minutes=15)
    ticks = make_tick_range(start, end)
    records, manifest = load_gdelt_v3_records(
        cache_dir=root / implementation["paths"]["gdelt_cache"],
        tickers=("INTC", "GILD", "GOOG", "BABA", "BA", "DIS", "T", "WMT", "FDX", "MU"),
        ticks=ticks,
        fetch_missing=True,
        timeout=timeout,
    )
    missing = [row for row in manifest if row.get("status") != "available"]
    return {
        "start_utc": start.isoformat(),
        "end_exclusive_utc": end.isoformat(),
        "ticks": len(ticks),
        "records": len(records),
        "missing_bins": len(missing),
    }


def _persist_state(path: Path, state: ShakedownStateV3) -> None:
    write_json_atomic(path, state.as_dict())


def run_shakedown_supervisor_v3(
    *,
    poll_seconds: int = DEFAULT_POLL_SECONDS,
    timeout: int = 30,
    stop_after_seconds: float | None = None,
) -> dict[str, object]:
    if poll_seconds <= 0 or poll_seconds > 60:
        raise ValueError("poll_seconds must be between 1 and 60")

    root, state_path, report_path, hn_store_path = _paths()
    state, mode = initialize_or_resume_state_v3(
        state_path=state_path,
        hn_store_path=hn_store_path,
    )
    if state.completed:
        return {
            "status": "already_complete",
            "mode": mode,
            "state": state.as_dict(),
            "report_path": str(report_path.relative_to(root)),
        }

    client = HackerNewsClientV3(timeout=timeout)
    next_gdelt = 0.0
    run_started = time.monotonic()

    while _utc_now() < state.target_end_utc:
        if (
            stop_after_seconds is not None
            and time.monotonic() - run_started >= stop_after_seconds
        ):
            break

        now = _utc_now()
        hn_attempts = state.hn_poll_attempts + 1
        hn_errors = state.hn_poll_errors
        gdelt_attempts = state.gdelt_refresh_attempts
        gdelt_errors = state.gdelt_refresh_errors

        try:
            with HNFirstObservedStoreV3(hn_store_path) as store:
                store.poll_once(client)
        except Exception:
            hn_errors += 1

        if time.monotonic() >= next_gdelt:
            gdelt_attempts += 1
            try:
                _fetch_recent_gdelt(timeout=timeout)
            except Exception:
                gdelt_errors += 1
            next_gdelt = time.monotonic() + GDELT_REFRESH_SECONDS

        state = ShakedownStateV3(
            started_at_utc=state.started_at_utc,
            target_end_utc=state.target_end_utc,
            last_heartbeat_utc=now,
            hn_poll_attempts=hn_attempts,
            hn_poll_errors=hn_errors,
            gdelt_refresh_attempts=gdelt_attempts,
            gdelt_refresh_errors=gdelt_errors,
            completed=False,
            passed=None,
        )
        _persist_state(state_path, state)

        remaining_to_target = (state.target_end_utc - _utc_now()).total_seconds()
        if remaining_to_target <= 0:
            break
        sleep_seconds = min(float(poll_seconds), remaining_to_target)
        if stop_after_seconds is not None:
            run_remaining = stop_after_seconds - (time.monotonic() - run_started)
            if run_remaining <= 0:
                break
            sleep_seconds = min(sleep_seconds, run_remaining)
        time.sleep(max(0.0, sleep_seconds))

    if _utc_now() < state.target_end_utc:
        return {
            "status": "paused_resumable",
            "mode": mode,
            "state": state.as_dict(),
            "state_path": str(state_path.relative_to(root)),
        }

    report = check_shakedown_v3(
        start_utc=state.started_at_utc,
        end_utc=state.target_end_utc,
        build_feature_diagnostic=True,
    )
    write_json_atomic(report_path, report)
    final_state = ShakedownStateV3(
        started_at_utc=state.started_at_utc,
        target_end_utc=state.target_end_utc,
        last_heartbeat_utc=_utc_now(),
        hn_poll_attempts=state.hn_poll_attempts,
        hn_poll_errors=state.hn_poll_errors,
        gdelt_refresh_attempts=state.gdelt_refresh_attempts,
        gdelt_refresh_errors=state.gdelt_refresh_errors,
        completed=True,
        passed=bool(report["passes"]),
    )
    _persist_state(state_path, final_state)
    return {
        "status": "complete_passed" if report["passes"] else "complete_failed",
        "mode": mode,
        "state": final_state.as_dict(),
        "report_path": str(report_path.relative_to(root)),
        "report": report,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Resume-safe foreground supervisor for the Protocol v3 excluded "
            "24-hour shakedown. It does not daemonize or freeze T0."
        )
    )
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status")
    status.set_defaults(command_func="status")

    run = sub.add_parser("run")
    run.add_argument("--poll-seconds", type=int, default=DEFAULT_POLL_SECONDS)
    run.add_argument("--timeout", type=int, default=30)
    run.set_defaults(command_func="run")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root, state_path, _, hn_store_path = _paths()
    if args.command_func == "status":
        print(
            json.dumps(
                shakedown_status_v3(
                    state_path=state_path,
                    hn_store_path=hn_store_path,
                ),
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    result = run_shakedown_supervisor_v3(
        poll_seconds=args.poll_seconds,
        timeout=args.timeout,
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] in {"complete_passed", "paused_resumable"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
