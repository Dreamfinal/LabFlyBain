from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .common import repo_root, sha256_file, write_json_atomic
from .config import load_frozen_config_v2
from .poc_pipeline_v2 import (
    acquire_sec_candidates_v2,
    build_episode_plan_v2,
    frozen_issuer_specs,
    make_gdelt_record_loader,
    materialize_episode_features_v2,
    parse_episode_pairs,
    parse_target_event_rows,
    validate_episode_plan_v2,
    validate_feature_dataset_v2,
    verify_selected_positive_headers_v2,
)
from .sec import SecClient


def _paths() -> tuple[Path, Path]:
    root = repo_root()
    return root, root / "experiments" / "LAB-001-market-loom"


def _sec_client(timeout: int) -> SecClient:
    try:
        return SecClient(timeout=timeout)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc


def _load_json(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"missing required artifact: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def cmd_status(_: argparse.Namespace) -> int:
    root, exp = _paths()
    config = load_frozen_config_v2()
    artifacts = {
        "sec_targets": exp / "manifests" / "poc-v2-sec-targets.json",
        "episode_plan": exp / "manifests" / "poc-v2-episode-plan.json",
        "sec_selected_verification": exp
        / "manifests"
        / "poc-v2-sec-selected-verification.json",
        "feature_manifest": exp / "manifests" / "poc-v2-feature-files.json",
        "scaler_manifest": exp / "manifests" / "poc-v2-scaler.json",
    }
    print(
        json.dumps(
            {
                "protocol_version": config["protocol_version"],
                "state_expected": "S20_EXPERIMENT_LOCKED",
                "issuer_count": len(frozen_issuer_specs(config)),
                "sec_user_agent_set": bool(os.environ.get("SEC_USER_AGENT")),
                "artifacts": {
                    key: {
                        "path": str(path.relative_to(root)),
                        "exists": path.exists(),
                    }
                    for key, path in artifacts.items()
                },
                "training_or_benchmark_command_available": False,
            },
            indent=2,
        )
    )
    return 0


def cmd_acquire_sec(args: argparse.Namespace) -> int:
    root, exp = _paths()
    config = load_frozen_config_v2()
    client = _sec_client(args.timeout)
    result = acquire_sec_candidates_v2(
        config=config,
        raw_root=root / "data" / "raw" / "sec-v2",
        target_manifest_path=exp / "manifests" / "poc-v2-sec-targets.json",
        source_manifest_path=exp / "manifests" / "poc-v2-sec-sources.json",
        client=client,
    )
    print(json.dumps(result, indent=2))
    return 0


def _merge_episode_shards(
    *,
    config: dict,
    shard_payloads: list[dict],
) -> dict:
    pairs: list[dict] = []
    audit: list[dict] = []
    sources: dict[tuple[object, ...], dict] = {}

    for shard in shard_payloads:
        payload = shard["payload"]
        pairs.extend(payload.get("pairs", []))
        audit.extend(payload.get("audit", []))
        for item in payload.get("source_files", []):
            key = (
                item.get("stamp"),
                item.get("status"),
                item.get("sha256"),
                item.get("bytes"),
            )
            sources[key] = item

    holdout_pairs = [row for row in pairs if row.get("split") == "holdout"]
    holdout_issuers = {str(row.get("ticker")) for row in holdout_pairs}
    holdout_sufficient = (
        len(holdout_pairs)
        >= int(config["episodes"]["holdout_min_observable_targets"])
        and len(holdout_issuers)
        >= int(config["episodes"]["holdout_min_distinct_target_issuers"])
    )

    return {
        "schema_version": 1,
        "kind": "poc_v2_episode_plan",
        "protocol_version": config["protocol_version"],
        "evidence_boundary": {
            "model_training": False,
            "model_tuning": False,
            "benchmark": False,
            "holdout_model_performance_inspected": False,
            "market_outcomes_used": False,
        },
        "pairs": pairs,
        "audit": audit,
        "source_files": sorted(
            sources.values(),
            key=lambda item: (
                str(item.get("stamp")),
                str(item.get("status")),
                str(item.get("sha256")),
            ),
        ),
        "holdout_sufficiency": {
            "admitted_pairs": len(holdout_pairs),
            "distinct_target_issuers": len(holdout_issuers),
            "minimum_pairs": int(
                config["episodes"]["holdout_min_observable_targets"]
            ),
            "minimum_distinct_issuers": int(
                config["episodes"]["holdout_min_distinct_target_issuers"]
            ),
            "passes": holdout_sufficient,
        },
    }


def cmd_build_episodes(args: argparse.Namespace) -> int:
    root, exp = _paths()
    config = load_frozen_config_v2()
    config_path = exp / "frozen_config_v2.json"
    target_path = exp / "manifests" / "poc-v2-sec-targets.json"
    target_payload = _load_json(target_path)
    target_events = parse_target_event_rows(target_payload["events"])
    loader = make_gdelt_record_loader(
        cache_dir=root / "data" / "cache" / "candidate_gdelt",
        fetch_missing=bool(args.fetch_missing),
        timeout=args.timeout,
    )

    shard_root = exp / "manifests" / "poc-v2-episode-shards"
    shard_root.mkdir(parents=True, exist_ok=True)
    target_sha = sha256_file(target_path)
    config_sha = sha256_file(config_path)
    shard_payloads: list[dict] = []
    specs = frozen_issuer_specs(config)

    for split in ("development", "tuning", "holdout"):
        for issuer in specs:
            shard_path = shard_root / f"{split}-{issuer.ticker}.json"
            shard = None
            if shard_path.exists() and not bool(getattr(args, "force_shards", False)):
                candidate = _load_json(shard_path)
                if (
                    candidate.get("target_manifest_sha256") == target_sha
                    and candidate.get("frozen_config_v2_sha256") == config_sha
                    and candidate.get("split") == split
                    and candidate.get("ticker") == issuer.ticker
                ):
                    shard = candidate
                    print(
                        json.dumps(
                            {
                                "episode_shard": {
                                    "split": split,
                                    "ticker": issuer.ticker,
                                    "status": "resume_cached",
                                    "pair_count": len(
                                        shard["payload"].get("pairs", [])
                                    ),
                                }
                            },
                            sort_keys=True,
                        ),
                        file=sys.stderr,
                        flush=True,
                    )

            if shard is None:
                payload = build_episode_plan_v2(
                    config=config,
                    target_events=target_events,
                    record_loader=loader,
                    include_splits=(split,),
                    include_tickers=(issuer.ticker,),
                    progress=lambda item: print(
                        json.dumps({"episode_progress": item}, sort_keys=True),
                        file=sys.stderr,
                        flush=True,
                    ),
                )
                shard = {
                    "schema_version": 1,
                    "kind": "poc_v2_episode_shard",
                    "split": split,
                    "ticker": issuer.ticker,
                    "target_manifest_sha256": target_sha,
                    "frozen_config_v2_sha256": config_sha,
                    "payload": payload,
                }
                write_json_atomic(shard_path, shard)
                print(
                    json.dumps(
                        {
                            "episode_shard": {
                                "split": split,
                                "ticker": issuer.ticker,
                                "status": "checkpoint_written",
                                "pair_count": len(payload.get("pairs", [])),
                                "path": str(shard_path.relative_to(root)),
                            }
                        },
                        sort_keys=True,
                    ),
                    file=sys.stderr,
                    flush=True,
                )

            shard_payloads.append(shard)

    payload = _merge_episode_shards(
        config=config,
        shard_payloads=shard_payloads,
    )
    output = exp / "manifests" / "poc-v2-episode-plan.json"
    write_json_atomic(output, payload)
    print(
        json.dumps(
            {
                "output": str(output.relative_to(root)),
                "pair_count": len(payload["pairs"]),
                "holdout_sufficiency": payload["holdout_sufficiency"],
                "fetch_missing": bool(args.fetch_missing),
                "shard_count": len(shard_payloads),
            },
            indent=2,
        )
    )
    return 0


def cmd_verify_selected_sec(args: argparse.Namespace) -> int:
    root, exp = _paths()
    plan = _load_json(exp / "manifests" / "poc-v2-episode-plan.json")
    pairs = parse_episode_pairs(plan["pairs"])
    client = _sec_client(args.timeout)
    result = verify_selected_positive_headers_v2(
        pairs=pairs,
        raw_root=root / "data" / "raw" / "sec-v2",
        verification_manifest_path=exp
        / "manifests"
        / "poc-v2-sec-selected-verification.json",
        source_manifest_path=exp
        / "manifests"
        / "poc-v2-sec-selected-filing-sources.json",
        client=client,
    )
    print(json.dumps(result, indent=2))
    return 0


def cmd_build_features(args: argparse.Namespace) -> int:
    root, exp = _paths()
    config = load_frozen_config_v2()
    plan = _load_json(exp / "manifests" / "poc-v2-episode-plan.json")
    verification = _load_json(
        exp / "manifests" / "poc-v2-sec-selected-verification.json"
    )
    pairs = parse_episode_pairs(plan["pairs"])
    verified_pair_ids = {
        str(row["pair_id"])
        for row in verification.get("verified", [])
        if row.get("matches_episode_t0") is True
    }
    pair_ids = {pair.pair_id for pair in pairs}
    if verified_pair_ids != pair_ids:
        raise SystemExit(
            "selected SEC positive verification does not cover every episode pair"
        )

    loader = make_gdelt_record_loader(
        cache_dir=root / "data" / "cache" / "candidate_gdelt",
        fetch_missing=False,
        timeout=args.timeout,
    )
    result = materialize_episode_features_v2(
        config=config,
        pairs=pairs,
        record_loader=loader,
        processed_root=root / "data" / "processed" / "poc-v2",
        scaler_manifest_path=exp / "manifests" / "poc-v2-scaler.json",
        feature_manifest_path=exp / "manifests" / "poc-v2-feature-files.json",
    )
    print(json.dumps(result, indent=2))
    return 0




def cmd_check_dataset(_: argparse.Namespace) -> int:
    root, exp = _paths()
    config = load_frozen_config_v2()
    targets = _load_json(exp / "manifests" / "poc-v2-sec-targets.json")
    episode_plan = _load_json(exp / "manifests" / "poc-v2-episode-plan.json")
    feature_manifest = _load_json(
        exp / "manifests" / "poc-v2-feature-files.json"
    )
    scaler_manifest = _load_json(exp / "manifests" / "poc-v2-scaler.json")
    target_events = parse_target_event_rows(targets["events"])

    episode_report = validate_episode_plan_v2(
        config=config,
        payload=episode_plan,
        target_events=target_events,
    )
    feature_report = validate_feature_dataset_v2(
        config=config,
        episode_payload=episode_plan,
        feature_manifest=feature_manifest,
        scaler_manifest=scaler_manifest,
    )
    payload = {
        "schema_version": 1,
        "kind": "poc_v2_dataset_integrity",
        "episode_plan": episode_report,
        "feature_dataset": feature_report,
        "valid": bool(episode_report["valid"] and feature_report["valid"]),
    }
    output = exp / "manifests" / "poc-v2-dataset-integrity.json"
    write_json_atomic(output, payload)
    print(json.dumps(payload, indent=2))
    if not payload["valid"]:
        raise SystemExit("POC v2 dataset integrity check failed")
    return 0


def cmd_build_all(args: argparse.Namespace) -> int:
    cmd_acquire_sec(args)
    episode_args = argparse.Namespace(
        fetch_missing=True,
        timeout=args.timeout,
    )
    cmd_build_episodes(episode_args)
    cmd_verify_selected_sec(args)
    cmd_build_features(args)
    cmd_check_dataset(args)
    return cmd_status(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "LAB-001 Protocol v2 S20 dataset-construction CLI. "
            "This CLI intentionally contains no training or benchmark commands."
        )
    )
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status")
    status.set_defaults(func=cmd_status)

    acquire = sub.add_parser("acquire-sec")
    acquire.add_argument("--timeout", type=int, default=60)
    acquire.set_defaults(func=cmd_acquire_sec)

    episodes = sub.add_parser("build-episodes")
    episodes.add_argument("--timeout", type=int, default=60)
    episodes.add_argument("--fetch-missing", action="store_true")
    episodes.set_defaults(func=cmd_build_episodes)

    verify = sub.add_parser("verify-selected-sec")
    verify.add_argument("--timeout", type=int, default=60)
    verify.set_defaults(func=cmd_verify_selected_sec)

    features = sub.add_parser("build-features")
    features.add_argument("--timeout", type=int, default=60)
    features.set_defaults(func=cmd_build_features)

    check = sub.add_parser("check-dataset")
    check.set_defaults(func=cmd_check_dataset)

    all_cmd = sub.add_parser("build-all")
    all_cmd.add_argument("--timeout", type=int, default=60)
    all_cmd.set_defaults(func=cmd_build_all)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
