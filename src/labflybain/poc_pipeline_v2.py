from __future__ import annotations

import csv
import gzip
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

from .common import repo_root, sha256_file, write_json_atomic
from .events import FilingEvent, merge_filing_events
from .gdelt_probe import ISSUERS
from .poc_v2 import (
    FEATURE_NAMES,
    PocFeatureTick,
    PocNewsRecord,
    TargetCandidate,
    build_poc_feature_ticks,
    episode_has_activity,
    episode_source_ticks,
    episode_ticks,
    far_from_targets,
    fit_robust_scaler,
    is_observable_target,
    load_gdelt_poc_records,
    select_positive_candidates,
    source_manifest_complete,
    weekly_negative_candidates,
)
from .sec import (
    SecClient,
    SecSourceRecord,
    fetch_all_submission_records,
    qualifying_current_reports_from_records,
    verify_acceptance_headers,
)
from .splits import parse_z, split_name
from .universe import entity_id_for_cik, normalize_cik


@dataclass(frozen=True)
class PocIssuerSpec:
    ticker: str
    cik: str
    entity_id: str
    target_form: str


@dataclass(frozen=True)
class PocTargetEvent:
    ticker: str
    cik: str
    entity_id: str
    target_form: str
    t0_utc: datetime
    accessions: tuple[str, ...]
    items: tuple[str, ...]
    split: str

    @property
    def primary_accession(self) -> str:
        if not self.accessions:
            raise ValueError("target event has no accession")
        return self.accessions[0]


@dataclass(frozen=True)
class EpisodePair:
    pair_id: str
    split: str
    ticker: str
    cik: str
    entity_id: str
    target_form: str
    positive_t0_utc: datetime
    positive_accessions: tuple[str, ...]
    positive_items: tuple[str, ...]
    negative_anchor_utc: datetime


RecordLoader = Callable[
    [str, Sequence[datetime]],
    tuple[tuple[PocNewsRecord, ...], tuple[dict[str, object], ...]],
]


def _repo_relative(path: Path) -> str:
    root = repo_root().resolve()
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(root))
    except ValueError:
        return str(resolved)


def _source_dict(source: SecSourceRecord) -> dict[str, object]:
    return {
        "url": source.url,
        "local_path": _repo_relative(Path(source.local_path)),
        "byte_size": source.byte_size,
        "sha256": source.sha256,
    }


def frozen_issuer_specs(config: dict[str, Any]) -> tuple[PocIssuerSpec, ...]:
    tickers = tuple(config["universe"]["tickers"])
    if len(tickers) != int(config["universe"]["issuer_count"]):
        raise ValueError("frozen POC issuer_count does not match ticker list")

    domestic = str(config["ground_truth"]["domestic_form"]).strip().upper()
    overrides = {
        str(ticker).upper(): str(form).strip().upper()
        for ticker, form in config["ground_truth"][
            "foreign_private_issuer_overrides"
        ].items()
    }

    specs: list[PocIssuerSpec] = []
    for ticker in tickers:
        if ticker not in ISSUERS:
            raise ValueError(f"frozen POC ticker lacks D-014 issuer metadata: {ticker}")
        cik = normalize_cik(str(ISSUERS[ticker]["cik"]))
        specs.append(
            PocIssuerSpec(
                ticker=ticker,
                cik=cik,
                entity_id=entity_id_for_cik(cik),
                target_form=overrides.get(ticker, domestic),
            )
        )
    return tuple(specs)


def _target_events_for_records(
    *,
    config: dict[str, Any],
    issuer: PocIssuerSpec,
    records: Iterable[dict[str, Any]],
) -> tuple[PocTargetEvent, ...]:
    split_config = config["splits"]
    start_utc = parse_z(split_config["development"][0])
    end_utc = parse_z(split_config["holdout"][1])
    filings = qualifying_current_reports_from_records(
        issuer.cik,
        records,
        target_form=issuer.target_form,
        qualifying_8k_items=set(config["ground_truth"]["qualifying_8k_items"]),
        start_utc=start_utc,
        end_utc=end_utc,
    )
    merged = merge_filing_events(
        filings,
        merge_hours=int(config["ground_truth"]["merge_hours"]),
    )

    result: list[PocTargetEvent] = []
    for event in merged:
        split = split_name(event.t0_utc, split_config)
        if split is None:
            continue
        result.append(
            PocTargetEvent(
                ticker=issuer.ticker,
                cik=issuer.cik,
                entity_id=issuer.entity_id,
                target_form=issuer.target_form,
                t0_utc=event.t0_utc.astimezone(timezone.utc),
                accessions=event.accessions,
                items=event.items,
                split=split,
            )
        )
    return tuple(result)


def target_event_rows(events: Iterable[PocTargetEvent]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for event in sorted(
        events,
        key=lambda item: (
            item.split,
            item.ticker,
            item.t0_utc,
            item.primary_accession,
        ),
    ):
        rows.append(
            {
                "ticker": event.ticker,
                "cik": event.cik,
                "entity_id": event.entity_id,
                "target_form": event.target_form,
                "t0_utc": event.t0_utc.isoformat(),
                "primary_accession": event.primary_accession,
                "accessions": list(event.accessions),
                "items": list(event.items),
                "split": event.split,
            }
        )
    return rows


def parse_target_event_rows(rows: Iterable[dict[str, Any]]) -> tuple[PocTargetEvent, ...]:
    events: list[PocTargetEvent] = []
    for row in rows:
        events.append(
            PocTargetEvent(
                ticker=str(row["ticker"]),
                cik=normalize_cik(str(row["cik"])),
                entity_id=str(row["entity_id"]),
                target_form=str(row["target_form"]).upper(),
                t0_utc=datetime.fromisoformat(str(row["t0_utc"])).astimezone(
                    timezone.utc
                ),
                accessions=tuple(str(value) for value in row["accessions"]),
                items=tuple(str(value) for value in row.get("items", [])),
                split=str(row["split"]),
            )
        )
    return tuple(events)


def acquire_sec_candidates_v2(
    *,
    config: dict[str, Any],
    raw_root: Path,
    target_manifest_path: Path,
    source_manifest_path: Path,
    client: SecClient,
) -> dict[str, object]:
    specs = frozen_issuer_specs(config)
    sec_v1 = {
        "submissions_url_template": "https://data.sec.gov/submissions/CIK{cik10}.json",
        "historical_submissions_url_template": "https://data.sec.gov/submissions/{filename}",
    }

    all_events: list[PocTargetEvent] = []
    all_sources: list[SecSourceRecord] = []

    for issuer in specs:
        records, sources = fetch_all_submission_records(
            client,
            issuer.cik,
            raw_root / "submissions",
            submissions_template=sec_v1["submissions_url_template"],
            historical_template=sec_v1["historical_submissions_url_template"],
        )
        all_sources.extend(sources)
        all_events.extend(
            _target_events_for_records(
                config=config,
                issuer=issuer,
                records=records,
            )
        )

    deduped_sources = {
        (source.url, source.sha256): source for source in all_sources
    }
    source_rows = [
        _source_dict(source)
        for source in sorted(
            deduped_sources.values(),
            key=lambda item: (item.url, item.local_path),
        )
    ]
    write_json_atomic(
        source_manifest_path,
        {
            "schema_version": 1,
            "kind": "poc_v2_sec_submission_sources",
            "protocol_version": config["protocol_version"],
            "sources": source_rows,
        },
    )
    write_json_atomic(
        target_manifest_path,
        {
            "schema_version": 1,
            "kind": "poc_v2_sec_target_candidates",
            "protocol_version": config["protocol_version"],
            "evidence_boundary": {
                "source": "SEC_EDGAR",
                "years": [2018, 2019, 2020],
                "model_outputs_used": False,
                "market_outcomes_used": False,
                "benchmark_results_used": False,
            },
            "issuers": [asdict(item) for item in specs],
            "events": target_event_rows(all_events),
        },
    )
    by_split = {"development": 0, "tuning": 0, "holdout": 0}
    for event in all_events:
        by_split[event.split] += 1
    return {
        "issuer_count": len(specs),
        "target_candidates": len(all_events),
        "target_candidates_by_split": by_split,
        "target_manifest_sha256": sha256_file(target_manifest_path),
        "source_manifest_sha256": sha256_file(source_manifest_path),
    }


def _event_candidate(event: PocTargetEvent) -> TargetCandidate:
    return TargetCandidate(
        t0_utc=event.t0_utc,
        cik=event.cik,
        accession=event.primary_accession,
    )


def _pair_id(event: PocTargetEvent, negative_anchor: datetime) -> str:
    payload = (
        f"{event.split}|{event.cik}|{event.primary_accession}|"
        f"{negative_anchor.astimezone(timezone.utc).isoformat()}"
    )
    import hashlib

    return f"P{hashlib.sha256(payload.encode('utf-8')).hexdigest()[:20]}"


def _source_file_key(record: dict[str, object]) -> tuple[object, ...]:
    return (
        record.get("stamp"),
        record.get("status"),
        record.get("sha256"),
        record.get("bytes"),
    )


def build_episode_plan_v2(
    *,
    config: dict[str, Any],
    target_events: Sequence[PocTargetEvent],
    record_loader: RecordLoader,
    progress: Callable[[dict[str, object]], None] | None = None,
    include_splits: Sequence[str] | None = None,
    include_tickers: Sequence[str] | None = None,
) -> dict[str, object]:
    specs = frozen_issuer_specs(config)

    def _emit_progress(payload: dict[str, object]) -> None:
        if progress is not None:
            progress(payload)

    event_by_ticker = {
        spec.ticker: tuple(
            event for event in target_events if event.ticker == spec.ticker
        )
        for spec in specs
    }
    source_records: dict[tuple[object, ...], dict[str, object]] = {}
    audit_rows: list[dict[str, object]] = []
    pairs: list[EpisodePair] = []

    split_config = config["splits"]
    max_pairs = int(
        config["episodes"]["max_positive_episodes_per_issuer_per_split"]
    )
    allowed_splits = set(include_splits or ("development", "tuning", "holdout"))
    allowed_tickers = set(include_tickers or (spec.ticker for spec in specs))
    unknown_splits = allowed_splits.difference({"development", "tuning", "holdout"})
    if unknown_splits:
        raise ValueError(f"unknown split filters: {sorted(unknown_splits)}")
    unknown_tickers = allowed_tickers.difference(spec.ticker for spec in specs)
    if unknown_tickers:
        raise ValueError(f"unknown ticker filters: {sorted(unknown_tickers)}")

    for split in ("development", "tuning", "holdout"):
        if split not in allowed_splits:
            continue
        split_start = parse_z(split_config[split][0])
        split_end = parse_z(split_config[split][1])

        for issuer in specs:
            if issuer.ticker not in allowed_tickers:
                continue
            official_all = event_by_ticker[issuer.ticker]
            official_split = tuple(
                event for event in official_all if event.split == split
            )
            all_target_times = tuple(event.t0_utc for event in official_all)

            # Sorting all official candidates by the frozen positive hash and then
            # lazily testing observability is equivalent to sorting the observable
            # subset by that same hash, while avoiding unnecessary GDELT downloads
            # after the per-issuer/split pair cap has been reached.
            ordered_official = select_positive_candidates(
                (_event_candidate(event) for event in official_split),
                split=split,
                limit=max(len(official_split), 1),
            )
            by_accession = {
                event.primary_accession: event for event in official_split
            }

            admitted = 0
            scanned = 0
            for ordered in ordered_official:
                if admitted >= max_pairs:
                    break
                scanned += 1
                event = by_accession[ordered.accession]
                _emit_progress(
                    {
                        "status": "target_scan_started",
                        "split": split,
                        "ticker": issuer.ticker,
                        "scanned": scanned,
                        "admitted": admitted,
                        "primary_accession": event.primary_accession,
                    }
                )

                obs_ticks = episode_ticks(
                    event.t0_utc,
                    pre_minutes=60,
                    post_minutes=120,
                )
                records, manifest = record_loader(issuer.ticker, obs_ticks)
                for item in manifest:
                    source_records[_source_file_key(item)] = dict(item)

                if not source_manifest_complete(manifest):
                    audit_rows.append(
                        {
                            "split": split,
                            "ticker": issuer.ticker,
                            "primary_accession": event.primary_accession,
                            "status": "observable_window_source_missing",
                        }
                    )
                    continue
                if not is_observable_target(records, t0_utc=event.t0_utc):
                    audit_rows.append(
                        {
                            "split": split,
                            "ticker": issuer.ticker,
                            "primary_accession": event.primary_accession,
                            "status": "source_unobservable",
                        }
                    )
                    continue

                positive_source_ticks = episode_source_ticks(event.t0_utc)
                positive_records, positive_manifest = record_loader(
                    issuer.ticker, positive_source_ticks
                )
                for item in positive_manifest:
                    source_records[_source_file_key(item)] = dict(item)
                if not source_manifest_complete(positive_manifest):
                    audit_rows.append(
                        {
                            "split": split,
                            "ticker": issuer.ticker,
                            "primary_accession": event.primary_accession,
                            "status": "positive_episode_source_missing",
                        }
                    )
                    continue

                negative_anchor: datetime | None = None
                negative_scanned = 0
                for candidate in weekly_negative_candidates(
                    positive_anchor_utc=event.t0_utc,
                    cik=issuer.cik,
                    split_start_utc=split_start,
                    split_end_exclusive_utc=split_end,
                    weeks_max=26,
                ):
                    negative_scanned += 1
                    _emit_progress(
                        {
                            "status": "negative_scan_started",
                            "split": split,
                            "ticker": issuer.ticker,
                            "primary_accession": event.primary_accession,
                            "negative_scanned": negative_scanned,
                            "candidate_anchor_utc": candidate.isoformat(),
                        }
                    )
                    if not far_from_targets(
                        candidate,
                        all_target_times,
                        minimum_hours=24,
                    ):
                        continue

                    # Eligibility requires active news in the emitted episode and
                    # complete source availability including the feature warmup.
                    # Probe the 15 emitted bins first; only an active candidate
                    # pays the cost of fetching/checking the 8 warmup bins.
                    emitted_ticks = episode_ticks(candidate)
                    negative_records, emitted_manifest = record_loader(
                        issuer.ticker, emitted_ticks
                    )
                    for item in emitted_manifest:
                        source_records[_source_file_key(item)] = dict(item)
                    if not source_manifest_complete(emitted_manifest):
                        continue
                    if not episode_has_activity(
                        negative_records,
                        emitted_ticks=emitted_ticks,
                    ):
                        continue

                    full_source_ticks = episode_source_ticks(candidate)
                    warmup_ticks = tuple(
                        tick for tick in full_source_ticks if tick < emitted_ticks[0]
                    )
                    _, warmup_manifest = record_loader(
                        issuer.ticker, warmup_ticks
                    )
                    for item in warmup_manifest:
                        source_records[_source_file_key(item)] = dict(item)
                    if not source_manifest_complete(warmup_manifest):
                        continue

                    negative_anchor = candidate
                    break

                if negative_anchor is None:
                    audit_rows.append(
                        {
                            "split": split,
                            "ticker": issuer.ticker,
                            "primary_accession": event.primary_accession,
                            "status": "negative_unavailable",
                        }
                    )
                    continue

                pair = EpisodePair(
                    pair_id=_pair_id(event, negative_anchor),
                    split=split,
                    ticker=issuer.ticker,
                    cik=issuer.cik,
                    entity_id=issuer.entity_id,
                    target_form=issuer.target_form,
                    positive_t0_utc=event.t0_utc,
                    positive_accessions=event.accessions,
                    positive_items=event.items,
                    negative_anchor_utc=negative_anchor,
                )
                pairs.append(pair)
                admitted += 1
                audit_rows.append(
                    {
                        "split": split,
                        "ticker": issuer.ticker,
                        "primary_accession": event.primary_accession,
                        "status": "admitted_pair",
                        "pair_id": pair.pair_id,
                    }
                )

            if progress is not None:
                progress(
                    {
                        "split": split,
                        "ticker": issuer.ticker,
                        "official_candidates": len(official_split),
                        "scanned_candidates": scanned,
                        "admitted_pairs": admitted,
                        "source_file_records_seen": len(source_records),
                    }
                )

    pair_rows = [
        {
            "pair_id": pair.pair_id,
            "split": pair.split,
            "ticker": pair.ticker,
            "cik": pair.cik,
            "entity_id": pair.entity_id,
            "target_form": pair.target_form,
            "positive_t0_utc": pair.positive_t0_utc.isoformat(),
            "positive_accessions": list(pair.positive_accessions),
            "positive_items": list(pair.positive_items),
            "negative_anchor_utc": pair.negative_anchor_utc.isoformat(),
        }
        for pair in pairs
    ]
    holdout_pairs = [pair for pair in pairs if pair.split == "holdout"]
    holdout_issuers = {pair.ticker for pair in holdout_pairs}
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
        "pairs": pair_rows,
        "audit": audit_rows,
        "source_files": sorted(
            source_records.values(),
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


def parse_episode_pairs(rows: Iterable[dict[str, Any]]) -> tuple[EpisodePair, ...]:
    result: list[EpisodePair] = []
    for row in rows:
        result.append(
            EpisodePair(
                pair_id=str(row["pair_id"]),
                split=str(row["split"]),
                ticker=str(row["ticker"]),
                cik=normalize_cik(str(row["cik"])),
                entity_id=str(row["entity_id"]),
                target_form=str(row["target_form"]),
                positive_t0_utc=datetime.fromisoformat(
                    str(row["positive_t0_utc"])
                ).astimezone(timezone.utc),
                positive_accessions=tuple(
                    str(value) for value in row["positive_accessions"]
                ),
                positive_items=tuple(
                    str(value) for value in row.get("positive_items", [])
                ),
                negative_anchor_utc=datetime.fromisoformat(
                    str(row["negative_anchor_utc"])
                ).astimezone(timezone.utc),
            )
        )
    return tuple(result)


def _write_feature_file(
    path: Path,
    ticks: Sequence[PocFeatureTick],
    *,
    transform: Callable[[Sequence[float]], Sequence[float]],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["entity_id", "tick_utc", *FEATURE_NAMES],
        )
        writer.writeheader()
        for tick in ticks:
            values = tuple(float(value) for value in transform(tick.values))
            row: dict[str, object] = {
                "entity_id": tick.entity_id,
                "tick_utc": tick.tick_utc.isoformat(),
            }
            row.update(dict(zip(FEATURE_NAMES, values)))
            writer.writerow(row)


def materialize_episode_features_v2(
    *,
    config: dict[str, Any],
    pairs: Sequence[EpisodePair],
    record_loader: RecordLoader,
    processed_root: Path,
    scaler_manifest_path: Path,
    feature_manifest_path: Path,
) -> dict[str, object]:
    raw_ticks: dict[tuple[str, str], tuple[PocFeatureTick, ...]] = {}
    development_ticks: list[PocFeatureTick] = []

    for pair in pairs:
        for kind, anchor in (
            ("positive", pair.positive_t0_utc),
            ("negative", pair.negative_anchor_utc),
        ):
            source_ticks = episode_source_ticks(anchor)
            records, manifest = record_loader(pair.ticker, source_ticks)
            if not source_manifest_complete(manifest):
                raise ValueError(
                    f"episode source files became incomplete for {pair.pair_id}/{kind}"
                )
            ticks = build_poc_feature_ticks(
                records,
                entity_id=pair.entity_id,
                ticks=episode_ticks(anchor),
            )
            raw_ticks[(pair.pair_id, kind)] = ticks
            if pair.split == "development":
                development_ticks.extend(ticks)

    scaler = fit_robust_scaler(development_ticks)
    write_json_atomic(
        scaler_manifest_path,
        {
            "schema_version": 1,
            "protocol_version": config["protocol_version"],
            "fit_split": "development",
            "feature_names": list(FEATURE_NAMES),
            "medians": list(scaler.medians),
            "denominators": list(scaler.denominators),
            "clip": [-8.0, 8.0],
        },
    )

    files: list[dict[str, object]] = []
    for pair in pairs:
        for kind in ("positive", "negative"):
            path = (
                processed_root
                / pair.split
                / pair.pair_id
                / f"{kind}.csv.gz"
            )
            _write_feature_file(
                path,
                raw_ticks[(pair.pair_id, kind)],
                transform=scaler.transform,
            )
            files.append(
                {
                    "pair_id": pair.pair_id,
                    "split": pair.split,
                    "kind": kind,
                    "path": _repo_relative(path),
                    "byte_size": path.stat().st_size,
                    "sha256": sha256_file(path),
                }
            )

    write_json_atomic(
        feature_manifest_path,
        {
            "schema_version": 1,
            "protocol_version": config["protocol_version"],
            "feature_names": list(FEATURE_NAMES),
            "scaler_manifest_path": _repo_relative(scaler_manifest_path),
            "scaler_manifest_sha256": sha256_file(scaler_manifest_path),
            "files": files,
        },
    )
    return {
        "pair_count": len(pairs),
        "feature_file_count": len(files),
        "scaler_manifest_sha256": sha256_file(scaler_manifest_path),
        "feature_manifest_sha256": sha256_file(feature_manifest_path),
    }


def make_gdelt_record_loader(
    *,
    cache_dir: Path,
    fetch_missing: bool,
    timeout: int,
) -> RecordLoader:
    def load(
        ticker: str,
        ticks: Sequence[datetime],
    ) -> tuple[tuple[PocNewsRecord, ...], tuple[dict[str, object], ...]]:
        return load_gdelt_poc_records(
            cache_dir=cache_dir,
            ticker=ticker,
            ticks=ticks,
            fetch_missing=fetch_missing,
            timeout=timeout,
        )

    return load


def verify_selected_positive_headers_v2(
    *,
    pairs: Sequence[EpisodePair],
    raw_root: Path,
    verification_manifest_path: Path,
    source_manifest_path: Path,
    client: SecClient,
) -> dict[str, object]:
    filings: list[FilingEvent] = []
    pair_by_key: dict[tuple[str, str], EpisodePair] = {}
    for pair in pairs:
        if not pair.positive_accessions:
            raise ValueError(f"pair has no positive accession: {pair.pair_id}")
        filing = FilingEvent(
            accepted_utc=pair.positive_t0_utc,
            cik=pair.cik,
            accession=pair.positive_accessions[0],
            items=pair.positive_items,
        )
        filings.append(filing)
        pair_by_key[(pair.cik, filing.accession)] = pair

    verified, sources = verify_acceptance_headers(
        client,
        filings,
        raw_root / "filing-text",
        submission_text_template=(
            "https://www.sec.gov/Archives/edgar/data/"
            "{cik_int}/{accession_nodash}/{accession}.txt"
        ),
    )
    verified_rows: list[dict[str, object]] = []
    for filing in verified:
        pair = pair_by_key[(filing.cik, filing.accession)]
        verified_rows.append(
            {
                "pair_id": pair.pair_id,
                "split": pair.split,
                "ticker": pair.ticker,
                "cik": filing.cik,
                "accession": filing.accession,
                "accepted_utc": filing.accepted_utc.isoformat(),
                "matches_episode_t0": filing.accepted_utc == pair.positive_t0_utc,
            }
        )
    if not all(bool(row["matches_episode_t0"]) for row in verified_rows):
        raise ValueError("selected SEC positive acceptance verification mismatch")

    deduped_sources = {
        (source.url, source.sha256): source for source in sources
    }
    write_json_atomic(
        source_manifest_path,
        {
            "schema_version": 1,
            "kind": "poc_v2_selected_sec_filing_sources",
            "sources": [
                _source_dict(source)
                for source in sorted(
                    deduped_sources.values(),
                    key=lambda item: (item.url, item.local_path),
                )
            ],
        },
    )
    write_json_atomic(
        verification_manifest_path,
        {
            "schema_version": 1,
            "kind": "poc_v2_selected_positive_acceptance_verification",
            "verified": verified_rows,
            "source_manifest_path": _repo_relative(source_manifest_path),
            "source_manifest_sha256": sha256_file(source_manifest_path),
        },
    )
    return {
        "verified_positive_count": len(verified_rows),
        "verification_manifest_sha256": sha256_file(
            verification_manifest_path
        ),
        "source_manifest_sha256": sha256_file(source_manifest_path),
    }


def validate_episode_plan_v2(
    *,
    config: dict[str, Any],
    payload: dict[str, Any],
    target_events: Sequence[PocTargetEvent],
) -> dict[str, object]:
    errors: list[str] = []
    pairs = parse_episode_pairs(payload.get("pairs", []))
    pair_ids = [pair.pair_id for pair in pairs]
    if len(pair_ids) != len(set(pair_ids)):
        errors.append("duplicate pair_id")

    target_index = {
        (event.ticker, event.primary_accession): event
        for event in target_events
    }
    targets_by_ticker = {
        spec.ticker: tuple(
            event.t0_utc for event in target_events if event.ticker == spec.ticker
        )
        for spec in frozen_issuer_specs(config)
    }
    counts: dict[tuple[str, str], int] = {}
    max_pairs = int(
        config["episodes"]["max_positive_episodes_per_issuer_per_split"]
    )

    for pair in pairs:
        key = (pair.split, pair.ticker)
        counts[key] = counts.get(key, 0) + 1
        if counts[key] > max_pairs:
            errors.append(
                f"pair cap exceeded for {pair.split}/{pair.ticker}"
            )

        target = target_index.get(
            (pair.ticker, pair.positive_accessions[0])
        )
        if target is None:
            errors.append(
                f"positive accession missing from target manifest: {pair.pair_id}"
            )
            continue
        if target.t0_utc != pair.positive_t0_utc:
            errors.append(f"positive t0 mismatch: {pair.pair_id}")
        if target.split != pair.split:
            errors.append(f"positive split mismatch: {pair.pair_id}")

        split_bounds = config["splits"][pair.split]
        split_start = parse_z(split_bounds[0])
        split_end = parse_z(split_bounds[1])
        valid_negatives = set(
            weekly_negative_candidates(
                positive_anchor_utc=pair.positive_t0_utc,
                cik=pair.cik,
                split_start_utc=split_start,
                split_end_exclusive_utc=split_end,
                weeks_max=26,
            )
        )
        if pair.negative_anchor_utc not in valid_negatives:
            errors.append(
                f"negative anchor not in frozen weekly schedule: {pair.pair_id}"
            )
        if not far_from_targets(
            pair.negative_anchor_utc,
            targets_by_ticker.get(pair.ticker, ()),
            minimum_hours=24,
        ):
            errors.append(
                f"negative anchor too close to official target: {pair.pair_id}"
            )

    holdout_pairs = [pair for pair in pairs if pair.split == "holdout"]
    holdout_issuers = {pair.ticker for pair in holdout_pairs}
    expected_holdout = payload.get("holdout_sufficiency", {})
    if expected_holdout:
        if int(expected_holdout.get("admitted_pairs", -1)) != len(holdout_pairs):
            errors.append("holdout admitted-pair count mismatch")
        if int(expected_holdout.get("distinct_target_issuers", -1)) != len(
            holdout_issuers
        ):
            errors.append("holdout distinct-issuer count mismatch")

    return {
        "valid": not errors,
        "errors": errors,
        "pair_count": len(pairs),
        "pairs_by_split": {
            split: sum(1 for pair in pairs if pair.split == split)
            for split in ("development", "tuning", "holdout")
        },
    }


def _resolve_artifact_path(path_value: str) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return repo_root() / path


def validate_feature_dataset_v2(
    *,
    config: dict[str, Any],
    episode_payload: dict[str, Any],
    feature_manifest: dict[str, Any],
    scaler_manifest: dict[str, Any],
) -> dict[str, object]:
    errors: list[str] = []
    pairs = parse_episode_pairs(episode_payload.get("pairs", []))
    pair_by_id = {pair.pair_id: pair for pair in pairs}

    if feature_manifest.get("feature_names") != list(FEATURE_NAMES):
        errors.append("feature manifest names do not match frozen v2 schema")
    if scaler_manifest.get("feature_names") != list(FEATURE_NAMES):
        errors.append("scaler feature names do not match frozen v2 schema")
    if scaler_manifest.get("fit_split") != "development":
        errors.append("scaler was not fit on development only")
    if len(scaler_manifest.get("medians", [])) != len(FEATURE_NAMES):
        errors.append("scaler median length mismatch")
    if len(scaler_manifest.get("denominators", [])) != len(FEATURE_NAMES):
        errors.append("scaler denominator length mismatch")

    expected_keys = {
        (pair.pair_id, kind)
        for pair in pairs
        for kind in ("positive", "negative")
    }
    actual_keys = {
        (str(row.get("pair_id")), str(row.get("kind")))
        for row in feature_manifest.get("files", [])
    }
    if actual_keys != expected_keys:
        errors.append("feature files do not cover exactly positive/negative for every pair")

    for row in feature_manifest.get("files", []):
        pair_id = str(row.get("pair_id"))
        kind = str(row.get("kind"))
        pair = pair_by_id.get(pair_id)
        if pair is None or kind not in {"positive", "negative"}:
            continue
        path = _resolve_artifact_path(str(row["path"]))
        if not path.exists():
            errors.append(f"missing feature file: {row['path']}")
            continue
        if sha256_file(path) != str(row.get("sha256")):
            errors.append(f"feature file hash mismatch: {row['path']}")
            continue

        anchor = (
            pair.positive_t0_utc
            if kind == "positive"
            else pair.negative_anchor_utc
        )
        expected_ticks = episode_ticks(anchor)
        with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            expected_fields = ["entity_id", "tick_utc", *FEATURE_NAMES]
            if reader.fieldnames != expected_fields:
                errors.append(f"feature columns mismatch: {row['path']}")
                continue
            rows = list(reader)
        if len(rows) != len(expected_ticks):
            errors.append(f"feature row count mismatch: {row['path']}")
            continue
        parsed_ticks: list[datetime] = []
        for feature_row in rows:
            if feature_row["entity_id"] != pair.entity_id:
                errors.append(f"entity_id mismatch: {row['path']}")
                break
            parsed_ticks.append(
                datetime.fromisoformat(feature_row["tick_utc"]).astimezone(
                    timezone.utc
                )
            )
            for name in FEATURE_NAMES:
                try:
                    value = float(feature_row[name])
                except (TypeError, ValueError):
                    errors.append(f"non-numeric feature {name}: {row['path']}")
                    break
                import math

                if not math.isfinite(value):
                    errors.append(f"non-finite feature {name}: {row['path']}")
                    break
        if tuple(parsed_ticks) != expected_ticks:
            errors.append(f"feature tick ordering mismatch: {row['path']}")

    return {
        "valid": not errors,
        "errors": errors,
        "pair_count": len(pairs),
        "expected_feature_files": len(expected_keys),
        "actual_feature_files": len(actual_keys),
    }
