from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path

from .code_baseline_v3_1 import RESULT_PATH as CODE_PATH, _cusum_routes, load_split_rows
from .common import repo_root, sha256_file, write_json_atomic
from .fly_bio_v3_1 import RESULT_PATH as FLY_PATH, fly_routes
from .historical_core_v3_1 import load_config
from .stream_v3 import load_gdelt_v3_records, make_tick_range


OUTPUT_ROOT = (
    repo_root()
    / "data"
    / "processed"
    / "historical-core-v3-1"
    / "semantic-packages"
    / "holdout"
)
MANIFEST_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "historical-core-v3-1-semantic-packages.json"
)


def _load(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_semantic_packages() -> dict[str, object]:
    root = repo_root()
    config = load_config()
    holdout = config["windows"]["holdout"]
    source_start = __import__("datetime").datetime.fromisoformat(
        holdout["source_start_utc"].replace("Z", "+00:00")
    )
    replay_end = __import__("datetime").datetime.fromisoformat(
        holdout["replay_end_exclusive_utc"].replace("Z", "+00:00")
    )
    source_ticks = make_tick_range(source_start, replay_end)
    tickers = tuple(config["universe"])
    records, manifest = load_gdelt_v3_records(
        cache_dir=root / "data" / "cache" / "candidate_gdelt",
        tickers=tickers,
        ticks=source_ticks,
        fetch_missing=False,
    )
    missing = [row for row in manifest if row.get("status") != "available"]
    if missing:
        raise RuntimeError(f"semantic package source bins missing: {missing[:3]}")

    rows = load_split_rows("holdout")
    code_params = {
        k: float(v)
        for k, v in dict(_load(CODE_PATH)["CODE_STRONG"]["params"]).items()
    }
    fly_params = {
        k: float(v)
        for k, v in dict(_load(FLY_PATH)["selected"]["params"]).items()
    }
    code_mask = _cusum_routes(rows, **code_params)
    fly_mask = fly_routes(rows, **fly_params)

    by_ticker: dict[str, list] = {ticker: [] for ticker in tickers}
    for record in records:
        by_ticker[record.entity_ticker].append(record)

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    package_rows: list[dict[str, object]] = []
    active_index = 0
    for row, code_route, fly_route in zip(rows, code_mask, fly_mask):
        if not row.active:
            continue
        active_index += 1
        evidence_start = row.tick_utc - timedelta(minutes=45)
        evidence = [
            record
            for record in by_ticker[row.ticker]
            if evidence_start <= record.first_observed_at_utc <= row.tick_utc
        ]
        evidence.sort(
            key=lambda item: (
                item.first_observed_at_utc,
                item.origin_id,
                item.source_record_id,
            )
        )
        package_id = f"{row.ticker}-{row.tick_utc.strftime('%Y%m%dT%H%M%SZ')}"
        payload = {
            "schema_version": 1,
            "kind": "historical_core_v3_1_editor_input",
            "package_id": package_id,
            "entity_ticker": row.ticker,
            "tick_utc": row.tick_utc.isoformat(),
            "window_start_utc": evidence_start.isoformat(),
            "window_end_utc": row.tick_utc.isoformat(),
            "causal_only": True,
            "sec_present": False,
            "market_outcomes_present": False,
            "reference_labels_present": False,
            "evidence": [
                {
                    "source_record_id": record.source_record_id,
                    "first_observed_at_utc": record.first_observed_at_utc.isoformat(),
                    "origin_id": record.origin_id,
                    "text_surface": record.text_surface,
                    "url": record.url,
                    "provenance_id": record.provenance_id,
                }
                for record in evidence
            ],
        }
        path = OUTPUT_ROOT / f"{package_id}.json"
        write_json_atomic(path, payload)
        package_rows.append(
            {
                "package_id": package_id,
                "ticker": row.ticker,
                "tick_utc": row.tick_utc.isoformat(),
                "path": str(path.relative_to(root)),
                "sha256": sha256_file(path),
                "evidence_count": len(evidence),
                "llm_everything": True,
                "code_to_llm": bool(code_route),
                "fly_to_llm": bool(fly_route),
            }
        )

    result = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_semantic_package_manifest",
        "split": "holdout",
        "active_packages": len(package_rows),
        "llm_everything_calls_planned": len(package_rows),
        "code_to_llm_calls_planned": sum(
            1 for row in package_rows if row["code_to_llm"]
        ),
        "fly_to_llm_calls_planned": sum(
            1 for row in package_rows if row["fly_to_llm"]
        ),
        "same_package_bytes_for_all_paths": True,
        "reference_labels_in_packages": False,
        "sec_in_packages": False,
        "market_outcomes_in_packages": False,
        "packages": package_rows,
    }
    write_json_atomic(MANIFEST_PATH, result)
    return result


if __name__ == "__main__":
    print(json.dumps(build_semantic_packages(), indent=2, sort_keys=True))
