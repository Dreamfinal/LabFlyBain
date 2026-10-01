from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Iterable

from .common import sha256_file, write_json_atomic
from .gdelt_probe import ISSUERS, association_hits, fetch_gkg, iter_gkg_rows
from .gdelt_registry import RegistryMatcher, load_registry


SURFACE_STRATA = ("org_and_surface", "surface_only")
SUPPORTING_AUDIT_LABELS = ("direct", "incidental_valid")
RISK_AUDIT_LABELS = ("probable_page_contamination", "unresolved")


def second_tuesday(year: int, month: int) -> dt.date:
    first = dt.date(year, month, 1)
    days_to_tuesday = (1 - first.weekday()) % 7
    return first + dt.timedelta(days=days_to_tuesday + 7)


def deterministic_development_days(
    years: Iterable[int] = (2018, 2019, 2020),
    months: Iterable[int] = (1, 4, 7, 10),
) -> list[str]:
    return [
        second_tuesday(year, month).strftime("%Y%m%d")
        for year in years
        for month in months
    ]


def requested_stamps(
    days: Iterable[str],
    hours: Iterable[int],
    minutes: Iterable[int],
) -> list[str]:
    return [
        f"{day}{hour:02d}{minute:02d}00"
        for day in days
        for hour in hours
        for minute in minutes
    ]


def topicality_included(*, org_hit: bool, surface_hit: bool) -> bool:
    _ = org_hit
    return surface_hit


def association_stratum(*, org_hit: bool, surface_hit: bool) -> str | None:
    if org_hit and surface_hit:
        return "org_and_surface"
    if org_hit:
        return "org_only"
    if surface_hit:
        return "surface_only"
    return None


def _resolve_repo_relative(config_path: Path, value: str) -> Path:
    candidate = Path(value)
    if candidate.is_absolute() or candidate.exists():
        return candidate
    resolved = config_path.resolve()
    for parent in (resolved.parent, *resolved.parents):
        if (parent / "AGENTS.md").exists():
            return parent / candidate
    return candidate


def _registry_matcher(config: dict, config_path: Path) -> RegistryMatcher | None:
    pool = config["candidate_pool"]
    registry_value = pool.get("alias_registry_path")
    if not registry_value:
        return None
    registry_path = _resolve_repo_relative(config_path, registry_value)
    if not registry_path.exists():
        raise ValueError(f"missing alias registry: {registry_path}")
    expected_hash = pool.get("alias_registry_sha256")
    if expected_hash and sha256_file(registry_path) != expected_hash:
        raise ValueError("alias registry hash does not match frozen config")
    registry = load_registry(registry_path)
    tickers = list(pool["tickers"])
    unknown = sorted(set(tickers).difference(registry.get("entries", {})))
    if unknown:
        raise ValueError(f"candidate pool contains issuers absent from registry: {unknown}")
    ineligible = sorted(
        ticker
        for ticker in tickers
        if not registry["entries"][ticker].get("registry_eligible")
    )
    if ineligible:
        raise ValueError(f"candidate pool contains ineligible registry entries: {ineligible}")
    return RegistryMatcher(registry, tickers)


def load_config(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    calendar = payload["development_calendar"]
    expected_days = deterministic_development_days(calendar["years"], calendar["months"])
    if calendar["day_rule"] != "second_tuesday_of_month_utc":
        raise ValueError("unsupported development day rule")
    if calendar["days_utc"] != expected_days:
        raise ValueError(
            f"development days do not match frozen rule: {calendar['days_utc']} != {expected_days}"
        )
    expected_bins = len(
        requested_stamps(
            calendar["days_utc"],
            calendar["sample_hours_utc"],
            calendar["sample_minutes"],
        )
    )
    if calendar["requested_bins"] != expected_bins:
        raise ValueError("development requested_bins does not match frozen grid")
    pool = payload["candidate_pool"]["tickers"]
    if payload["candidate_pool"].get("alias_registry_path"):
        _registry_matcher(payload, path)
    else:
        unknown = sorted(set(pool).difference(ISSUERS))
        if unknown:
            raise ValueError(
                f"candidate pool contains issuers without frozen aliases: {unknown}"
            )
    if payload["topicality_contract"]["name"] != "surface_required_v1":
        raise ValueError("unsupported topicality contract")
    return payload


def _empty_bin_stats(tickers: Iterable[str]) -> dict[str, dict[str, object]]:
    return {
        ticker: {
            "rows": 0,
            "sources": set(),
            "source_counts": Counter(),
        }
        for ticker in tickers
    }


def scan_stamps(
    *,
    cache_dir: Path,
    stamps: list[str],
    tickers: list[str],
    fetch_missing: bool,
    timeout: int,
    matcher: RegistryMatcher | None = None,
) -> dict[str, object]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    availability: dict[str, str] = {}
    file_manifest: list[dict[str, object]] = []
    bin_stats: dict[str, dict[str, dict[str, object]]] = {}
    strata_counts = {
        ticker: {"org_and_surface": 0, "org_only": 0, "surface_only": 0}
        for ticker in tickers
    }

    for stamp in stamps:
        path = cache_dir / f"{stamp}.gkg.csv.zip"
        if path.exists():
            status = "available"
        elif fetch_missing:
            path_or_none, status = fetch_gkg(cache_dir, stamp, timeout=timeout)
            path = path_or_none if path_or_none is not None else path
        else:
            status = "not_cached"

        availability[stamp] = status
        if status != "available":
            file_manifest.append({"stamp": stamp, "status": status})
            continue

        file_manifest.append(
            {
                "stamp": stamp,
                "status": "available",
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
        )
        per_ticker = _empty_bin_stats(tickers)

        for record in iter_gkg_rows(path, stamp):
            if matcher is None:
                org_hits, surface_hits = association_hits(
                    record["org_names"],
                    record["title"],
                    record["url"],
                )
            else:
                org_hits, surface_hits = matcher.association_hits(
                    record["org_names"],
                    record["title"],
                    record["url"],
                )
            candidate_hits = (org_hits | surface_hits).intersection(tickers)
            for ticker in candidate_hits:
                org_hit = ticker in org_hits
                surface_hit = ticker in surface_hits
                stratum = association_stratum(org_hit=org_hit, surface_hit=surface_hit)
                if stratum is None:
                    continue
                strata_counts[ticker][stratum] += 1
                if not topicality_included(org_hit=org_hit, surface_hit=surface_hit):
                    continue
                stats = per_ticker[ticker]
                stats["rows"] = int(stats["rows"]) + 1
                source = record["source"]
                if source:
                    stats["sources"].add(source)
                    stats["source_counts"][source] += 1

        bin_stats[stamp] = per_ticker

    return {
        "availability": availability,
        "file_manifest": file_manifest,
        "bin_stats": bin_stats,
        "strata_counts": strata_counts,
    }


def _day_metric(
    *,
    day: str,
    stamps: list[str],
    availability: dict[str, str],
    bin_stats: dict[str, dict[str, dict[str, object]]],
    ticker: str,
) -> dict[str, object]:
    day_stamps = [stamp for stamp in stamps if stamp.startswith(day)]
    available_stamps = [
        stamp for stamp in day_stamps if availability.get(stamp) == "available"
    ]
    rows = 0
    active_bins = 0
    sources: set[str] = set()
    rows_per_bin: list[int | None] = []
    for stamp in day_stamps:
        if availability.get(stamp) != "available":
            rows_per_bin.append(None)
            continue
        stats = bin_stats[stamp][ticker]
        count = int(stats["rows"])
        rows_per_bin.append(count)
        rows += count
        if count > 0:
            active_bins += 1
        sources.update(stats["sources"])
    return {
        "requested_bins": len(day_stamps),
        "available_bins": len(available_stamps),
        "missing_bins": len(day_stamps) - len(available_stamps),
        "rows": rows,
        "active_bins": active_bins,
        "active_bin_fraction": (
            active_bins / len(available_stamps) if available_stamps else None
        ),
        "distinct_sources": len(sources),
        "rows_per_bin": rows_per_bin,
    }


def aggregate_qualification(
    *,
    config: dict,
    stamps: list[str],
    scan: dict[str, object],
) -> dict[str, dict[str, object]]:
    days = config["development_calendar"]["days_utc"]
    tickers = config["candidate_pool"]["tickers"]
    rule = config["qualification_rule"]
    availability = scan["availability"]
    bin_stats = scan["bin_stats"]
    strata_counts = scan["strata_counts"]
    results: dict[str, dict[str, object]] = {}

    for ticker in tickers:
        by_day = {
            day: _day_metric(
                day=day,
                stamps=stamps,
                availability=availability,
                bin_stats=bin_stats,
                ticker=ticker,
            )
            for day in days
        }
        available_days = [
            day for day, metric in by_day.items() if metric["available_bins"] > 0
        ]
        active_days = [
            day for day in available_days if int(by_day[day]["rows"]) > 0
        ]
        available_bins = sum(int(by_day[day]["available_bins"]) for day in days)
        active_bins = sum(int(by_day[day]["active_bins"]) for day in days)
        total_rows = sum(int(by_day[day]["rows"]) for day in days)

        sources: set[str] = set()
        for stamp in stamps:
            if availability.get(stamp) == "available":
                sources.update(bin_stats[stamp][ticker]["sources"])

        active_day_source_counts = [
            int(by_day[day]["distinct_sources"]) for day in active_days
        ]
        median_sources = (
            statistics.median(active_day_source_counts)
            if active_day_source_counts
            else 0.0
        )
        active_day_fraction = (
            len(active_days) / len(available_days) if available_days else 0.0
        )
        active_bin_fraction = active_bins / available_bins if available_bins else 0.0

        active_days_by_year: dict[str, int] = {}
        available_days_by_year: dict[str, int] = {}
        for year in config["development_calendar"]["years"]:
            year_text = str(year)
            year_available = [day for day in available_days if day.startswith(year_text)]
            year_active = [day for day in active_days if day.startswith(year_text)]
            available_days_by_year[year_text] = len(year_available)
            active_days_by_year[year_text] = len(year_active)

        failures: list[str] = []
        if active_day_fraction < float(rule["min_active_day_fraction"]):
            failures.append("active_day_fraction")
        if active_bin_fraction < float(rule["min_active_bin_fraction"]):
            failures.append("active_bin_fraction")
        if median_sources < float(rule["min_median_distinct_sources_per_active_day"]):
            failures.append("median_distinct_sources_per_active_day")
        if len(sources) < int(rule["min_total_distinct_sources"]):
            failures.append("total_distinct_sources")
        min_year_days = int(rule["min_active_days_each_development_year"])
        for year_text, count in active_days_by_year.items():
            if available_days_by_year[year_text] < min_year_days:
                failures.append(f"insufficient_available_days_{year_text}")
            elif count < min_year_days:
                failures.append(f"active_days_{year_text}")

        strata = strata_counts[ticker]
        results[ticker] = {
            "qualified": not failures,
            "qualification_failures": failures,
            "available_days": len(available_days),
            "active_days": len(active_days),
            "active_day_fraction": active_day_fraction,
            "available_bins": available_bins,
            "active_bins": active_bins,
            "active_bin_fraction": active_bin_fraction,
            "included_rows": total_rows,
            "total_distinct_sources": len(sources),
            "median_distinct_sources_per_active_day": median_sources,
            "active_days_by_year": active_days_by_year,
            "available_days_by_year": available_days_by_year,
            "strata_counts": strata,
            "org_only_rows_excluded": int(strata["org_only"]),
            "by_day": by_day,
        }
    return results


def rank_qualified(results: dict[str, dict[str, object]]) -> list[str]:
    eligible = [
        (ticker, metric)
        for ticker, metric in results.items()
        if bool(metric["qualified"])
    ]
    eligible.sort(
        key=lambda item: (
            -float(item[1]["active_day_fraction"]),
            -float(item[1]["active_bin_fraction"]),
            -int(item[1]["total_distinct_sources"]),
            item[0],
        )
    )
    return [ticker for ticker, _ in eligible]


def run_development_qualification(
    *,
    cache_dir: Path,
    config_path: Path,
    output_path: Path,
    fetch_missing: bool,
    timeout: int,
) -> dict[str, object]:
    config = load_config(config_path)
    matcher = _registry_matcher(config, config_path)
    calendar = config["development_calendar"]
    stamps = requested_stamps(
        calendar["days_utc"],
        calendar["sample_hours_utc"],
        calendar["sample_minutes"],
    )
    scan = scan_stamps(
        cache_dir=cache_dir,
        stamps=stamps,
        tickers=config["candidate_pool"]["tickers"],
        fetch_missing=fetch_missing,
        timeout=timeout,
        matcher=matcher,
    )
    results = aggregate_qualification(config=config, stamps=stamps, scan=scan)
    ranked = rank_qualified(results)
    payload: dict[str, object] = {
        "schema_version": 1,
        "experiment": config["experiment"],
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "state": config["state"],
        "purpose": "Development-only GDELT issuer qualification under the frozen surface-required topicality contract. Not a benchmark.",
        "not_a_benchmark": True,
        "config_path": str(config_path.as_posix()),
        "config_sha256": sha256_file(config_path),
        "clock_contract": {
            "decision_ref": "D-013",
            "canonical_candidate_clock": "15-minute GDELT observation timestamp",
        },
        "association_contract": {
            "decision_refs": ["D-014", "D-015"],
            "name": config["topicality_contract"]["name"],
            "primary_inclusion": config["topicality_contract"]["primary_inclusion"],
            "org_only_policy": config["topicality_contract"]["org_only_policy"],
        },
        "sampling": {
            "days_utc": calendar["days_utc"],
            "sample_hours_utc": calendar["sample_hours_utc"],
            "sample_minutes": calendar["sample_minutes"],
            "requested_bins": len(stamps),
            "available_bins": sum(
                1 for status in scan["availability"].values() if status == "available"
            ),
            "missing_or_unavailable_bins": [
                stamp
                for stamp, status in scan["availability"].items()
                if status != "available"
            ],
        },
        "qualification_rule": config["qualification_rule"],
        "candidate_pool": config["candidate_pool"],
        "qualified_tickers_ranked": ranked,
        "qualified_count": len(ranked),
        "issuer_metrics": results,
        "file_provenance": scan["file_manifest"],
    }
    write_json_atomic(output_path, payload)
    return payload


def validate_topicality_audits(
    *,
    config_path: Path,
    audit_paths: list[Path],
    output_path: Path,
) -> dict[str, object]:
    config = load_config(config_path)
    seen_hashes: set[str] = set()
    by_stratum: dict[str, Counter[str]] = {}
    source_manifests: list[dict[str, object]] = []

    for path in audit_paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        source_manifests.append(
            {
                "path": str(path.as_posix()),
                "sha256": sha256_file(path),
                "rows": len(payload.get("rows", [])),
            }
        )
        for row in payload.get("rows", []):
            key = row.get("hash") or json.dumps(row, sort_keys=True)
            if key in seen_hashes:
                continue
            seen_hashes.add(key)
            stratum = row.get("stratum", "unknown")
            label = row.get("label", "unlabeled")
            by_stratum.setdefault(stratum, Counter())[label] += 1

    summary: dict[str, dict[str, object]] = {}
    for stratum, counts in sorted(by_stratum.items()):
        reviewed = sum(counts.values())
        supporting = sum(counts[label] for label in SUPPORTING_AUDIT_LABELS)
        risk = sum(counts[label] for label in RISK_AUDIT_LABELS)
        summary[stratum] = {
            "reviewed": reviewed,
            "labels": dict(sorted(counts.items())),
            "supporting_issuer_mention_rows": supporting,
            "contamination_or_unresolved_rows": risk,
        }

    surface_reviewed = sum(
        int(summary.get(stratum, {}).get("reviewed", 0))
        for stratum in SURFACE_STRATA
    )
    surface_risk = sum(
        int(summary.get(stratum, {}).get("contamination_or_unresolved_rows", 0))
        for stratum in SURFACE_STRATA
    )
    org_only = summary.get("org_only", {})
    payload = {
        "schema_version": 1,
        "experiment": config["experiment"],
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "purpose": "Empirical validation summary for the frozen surface-required GDELT inclusion contract using previously committed deterministic manual audits.",
        "not_a_production_precision_estimate": True,
        "config_path": str(config_path.as_posix()),
        "config_sha256": sha256_file(config_path),
        "audit_sources": source_manifests,
        "unique_reviewed_rows": len(seen_hashes),
        "by_stratum": summary,
        "contract_check": {
            "surface_reviewed_rows": surface_reviewed,
            "surface_contamination_or_unresolved_rows": surface_risk,
            "org_only_reviewed_rows": int(org_only.get("reviewed", 0)),
            "org_only_contamination_or_unresolved_rows": int(
                org_only.get("contamination_or_unresolved_rows", 0)
            ),
            "supports_surface_required_v1": (
                surface_reviewed > 0
                and surface_risk == 0
                and int(org_only.get("contamination_or_unresolved_rows", 0)) > 0
            ),
        },
        "interpretation_limit": "These rows were deterministically selected diagnostics, not a random production sample. The result validates a conservative inclusion policy for continued S10 instrumentation only.",
    }
    write_json_atomic(output_path, payload)
    return payload


def run_drift_validation(
    *,
    cache_dir: Path,
    config_path: Path,
    qualification_path: Path,
    output_path: Path,
    fetch_missing: bool,
    timeout: int,
) -> dict[str, object]:
    config = load_config(config_path)
    matcher = _registry_matcher(config, config_path)
    qualification = json.loads(qualification_path.read_text(encoding="utf-8"))
    qualified = list(qualification["qualified_tickers_ranked"])
    drift = config["drift_validation"]
    stamps = requested_stamps(
        drift["days_utc"],
        drift["sample_hours_utc"],
        drift["sample_minutes"],
    )
    tickers = config["candidate_pool"]["tickers"]
    scan = scan_stamps(
        cache_dir=cache_dir,
        stamps=stamps,
        tickers=tickers,
        fetch_missing=fetch_missing,
        timeout=timeout,
        matcher=matcher,
    )
    by_ticker: dict[str, object] = {}
    for ticker in tickers:
        by_day = {
            day: _day_metric(
                day=day,
                stamps=stamps,
                availability=scan["availability"],
                bin_stats=scan["bin_stats"],
                ticker=ticker,
            )
            for day in drift["days_utc"]
        }
        by_ticker[ticker] = {
            "qualified_in_development": ticker in qualified,
            "strata_counts": scan["strata_counts"][ticker],
            "org_only_rows_excluded": int(scan["strata_counts"][ticker]["org_only"]),
            "by_day": by_day,
        }

    payload = {
        "schema_version": 1,
        "experiment": config["experiment"],
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "purpose": "Later-period drift validation under the already-frozen development-only issuer qualification and surface-required topicality contract. Not a benchmark and not an issuer reselection step.",
        "not_a_benchmark": True,
        "selection_effect": "none",
        "config_path": str(config_path.as_posix()),
        "config_sha256": sha256_file(config_path),
        "qualification_path": str(qualification_path.as_posix()),
        "qualification_sha256": sha256_file(qualification_path),
        "qualified_tickers_from_development": qualified,
        "sampling": {
            "days_utc": drift["days_utc"],
            "sample_hours_utc": drift["sample_hours_utc"],
            "sample_minutes": drift["sample_minutes"],
            "requested_bins": len(stamps),
            "available_bins": sum(
                1 for status in scan["availability"].values() if status == "available"
            ),
            "missing_or_unavailable_bins": [
                stamp
                for stamp, status in scan["availability"].items()
                if status != "available"
            ],
        },
        "issuer_metrics": by_ticker,
        "file_provenance": scan["file_manifest"],
        "interpretation_limit": "The later dates are drift diagnostics only. They cannot change the development selection rule or qualified set.",
    }
    write_json_atomic(output_path, payload)
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="LAB-001 S10 GDELT development-only issuer qualification"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    topicality = sub.add_parser("validate-topicality")
    topicality.add_argument("--config", type=Path, required=True)
    topicality.add_argument("--audit", type=Path, action="append", required=True)
    topicality.add_argument("--output", type=Path, required=True)

    qualify = sub.add_parser("qualify")
    qualify.add_argument("--config", type=Path, required=True)
    qualify.add_argument("--cache", type=Path, required=True)
    qualify.add_argument("--output", type=Path, required=True)
    qualify.add_argument("--fetch-missing", action="store_true")
    qualify.add_argument("--timeout", type=int, default=60)

    drift = sub.add_parser("drift")
    drift.add_argument("--config", type=Path, required=True)
    drift.add_argument("--cache", type=Path, required=True)
    drift.add_argument("--qualification", type=Path, required=True)
    drift.add_argument("--output", type=Path, required=True)
    drift.add_argument("--fetch-missing", action="store_true")
    drift.add_argument("--timeout", type=int, default=60)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "validate-topicality":
        payload = validate_topicality_audits(
            config_path=args.config,
            audit_paths=args.audit,
            output_path=args.output,
        )
        print(json.dumps(payload["contract_check"], indent=2))
        return 0
    if args.command == "qualify":
        payload = run_development_qualification(
            cache_dir=args.cache,
            config_path=args.config,
            output_path=args.output,
            fetch_missing=args.fetch_missing,
            timeout=args.timeout,
        )
        print(
            json.dumps(
                {
                    "requested_bins": payload["sampling"]["requested_bins"],
                    "available_bins": payload["sampling"]["available_bins"],
                    "qualified_tickers_ranked": payload["qualified_tickers_ranked"],
                },
                indent=2,
            )
        )
        return 0
    payload = run_drift_validation(
        cache_dir=args.cache,
        config_path=args.config,
        qualification_path=args.qualification,
        output_path=args.output,
        fetch_missing=args.fetch_missing,
        timeout=args.timeout,
    )
    print(
        json.dumps(
            {
                "requested_bins": payload["sampling"]["requested_bins"],
                "available_bins": payload["sampling"]["available_bins"],
                "qualified_tickers_from_development": payload[
                    "qualified_tickers_from_development"
                ],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
