from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import sqlite3
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

from .common import sha256_file, write_json_atomic
from .gdelt_probe import (
    ISSUERS as LEGACY_ISSUERS,
    association_hits as legacy_association_hits,
    normalize,
)

TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9.&'’\-]*")
SEPARATOR_RE = re.compile(r"\s(?:-|–|—)\s|[:;|]")
LEADING_BOILERPLATE = (
    re.compile(r"^(?:why|is|are|was|were|will|can|could|should|would|has|have|had|does|do|did)\s+", re.I),
    re.compile(r"^(?:should\s+(?:you|value investors)\s+buy|why\s+is|why\s+are)\s+", re.I),
    re.compile(r"^(?:options? now available for|now available for|a beat in the cards for)\s+", re.I),
    re.compile(r"^(?:analysts? estimate|implied volatility surging for|cash dividend on the way from)\s+", re.I),
    re.compile(r"^(?:reasons? (?:why )?(?:you )?should (?:buy|sell))\s+", re.I),
)
CORPORATE_SUFFIX_ONLY = {
    "inc", "corp", "corporation", "company", "co", "ltd", "limited", "plc",
    "group", "holdings", "holding", "nv", "sa", "ag", "lp", "llc", "the",
    "and", "of",
}


def _marker_pattern(ticker: str, markets: Iterable[str]) -> re.Pattern[str]:
    market_part = "|".join(re.escape(value) for value in markets)
    return re.compile(
        rf"\(\s*(?:(?:{market_part})\s*:?\s*)?{re.escape(ticker)}\s*\)",
        re.I,
    )


def _clean_anchor_prefix(prefix: str) -> str:
    segments = SEPARATOR_RE.split(prefix)
    candidate = segments[-1].strip() if segments else prefix.strip()
    previous = None
    while candidate and candidate != previous:
        previous = candidate
        for pattern in LEADING_BOILERPLATE:
            candidate = pattern.sub("", candidate).strip()
        candidate = re.sub(r"^(?:and|or)\s+", "", candidate, flags=re.I).strip()
    candidate = re.sub(r"['’]s$", "", candidate).strip()
    words = TOKEN_RE.findall(candidate)
    return " ".join(words[-8:]).strip()


def _safe_alias_candidate(text: str, policy: dict) -> tuple[bool, str | None]:
    normalized = normalize(text)
    tokens = normalized.split()
    if not tokens:
        return False, "empty"
    if len(tokens) > int(policy["max_name_tokens"]):
        return False, "too_many_tokens"
    if any(character.isdigit() for character in normalized):
        return False, "contains_digit"

    blocked = (
        set(policy["blocked_entity_tokens"])
        | set(policy["blocked_provider_tokens"])
        | set(policy["blocked_narrative_tokens"])
        | set(policy["blocked_finance_tokens"])
    )
    if any(token in blocked for token in tokens):
        return False, "blocked_token"
    if tokens[-1] in {"and", "of", "the"}:
        return False, "dangling_connector"
    if len(tokens) == 1:
        deny = set(policy["ambiguous_single_token_denylist"])
        if tokens[0] in deny or len(tokens[0]) < 5:
            return False, "ambiguous_single_token"
    return True, None


def _root_tokens(normalized: str, policy: dict) -> set[str]:
    stops = set(policy["corporate_stop_tokens_for_root_check"]) | CORPORATE_SUFFIX_ONLY
    return {token for token in normalized.split() if token not in stops}


def _anchor_alias_counts(
    conn: sqlite3.Connection,
    *,
    ticker: str,
    start_utc: str,
    end_utc: str,
    markets: Iterable[str],
) -> tuple[Counter[str], dict[str, Counter[str]]]:
    marker = _marker_pattern(ticker, markets)
    normalized_counts: Counter[str] = Counter()
    raw_forms: dict[str, Counter[str]] = defaultdict(Counter)
    rows = conn.execute(
        """
        SELECT title
        FROM articles
        WHERE ticker = ? AND ts_utc >= ? AND ts_utc < ?
        """,
        (ticker, start_utc, end_utc),
    )
    for (title,) in rows:
        for match in marker.finditer(title):
            candidate = _clean_anchor_prefix(title[: match.start()])
            if not candidate:
                continue
            key = normalize(candidate)
            if not key:
                continue
            normalized_counts[key] += 1
            raw_forms[key][candidate] += 1
    return normalized_counts, raw_forms


def _automatic_alias_family(
    counts: Counter[str],
    raw_forms: dict[str, Counter[str]],
    policy: dict,
) -> tuple[list[dict[str, object]], list[str]]:
    safe: list[tuple[str, int, str]] = []
    for normalized, count in counts.items():
        raw = raw_forms[normalized].most_common(1)[0][0]
        okay, _ = _safe_alias_candidate(raw, policy)
        if okay:
            safe.append((normalized, int(count), raw))
    safe.sort(key=lambda item: (-item[1], item[0]))
    if not safe:
        return [], ["no_safe_anchor_alias"]

    primary_norm, primary_count, _ = safe[0]
    if primary_count < int(policy["minimum_primary_anchor_count"]):
        return [], ["primary_anchor_support"]

    min_secondary = max(
        int(policy["minimum_secondary_anchor_count"]),
        math.ceil(
            primary_count
            * float(policy["minimum_secondary_support_fraction_of_primary"])
        ),
    )
    primary_root = _root_tokens(primary_norm, policy)
    supported = [row for row in safe if row[1] >= min_secondary]
    disjoint = [
        normalized
        for normalized, _, _ in supported
        if normalized != primary_norm
        and primary_root
        and not (primary_root & _root_tokens(normalized, policy))
    ]
    if disjoint:
        return [], ["possible_identity_shift"]

    selected: list[dict[str, object]] = []
    for normalized, count, raw in safe:
        if normalized != primary_norm and count < min_secondary:
            continue
        root = _root_tokens(normalized, policy)
        if normalized != primary_norm and primary_root and root != primary_root:
            continue
        token_count = len(normalized.split())
        selected.append(
            {
                "text": raw,
                "normalized": normalized,
                "anchor_count": count,
                "token_count": token_count,
                "source": "fnspid_development_parenthetical_anchor",
                "organization_exact": token_count > 1,
                "title_surface": (
                    "disabled"
                    if token_count == 1
                    else "normalized_token_boundary"
                ),
                "url_path_surface": token_count > 1,
            }
        )

    if policy.get("require_multiword_family", True) and not any(
        int(alias["token_count"]) > 1 for alias in selected
    ):
        return [], ["no_multiword_same_root_family"]
    return selected, []


def _legacy_aliases(ticker: str) -> list[dict[str, object]]:
    meta = LEGACY_ISSUERS[ticker]
    aliases: list[dict[str, object]] = []
    seen: set[str] = set()
    for raw in list(meta["legal"]) + list(meta["brand"]):
        normalized = normalize(raw)
        if normalized in seen:
            continue
        seen.add(normalized)
        aliases.append(
            {
                "text": raw,
                "normalized": normalized,
                "anchor_count": None,
                "token_count": len(normalized.split()),
                "source": "legacy_D014_D016_hand_reviewed",
                "organization_exact": True,
                "title_surface": "legacy_guard",
                "url_path_surface": "legacy_guard",
            }
        )
    return aliases


def _canonical_evidence_digest(raw_candidates: list[dict], entries: dict[str, dict]) -> str:
    payload = {"raw_candidates": raw_candidates, "entries": entries}
    encoded = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def build_registry_manifest(
    *,
    news_db: Path,
    policy_path: Path,
    output_path: Path,
) -> dict[str, object]:
    policy_doc = json.loads(policy_path.read_text(encoding="utf-8"))
    selection = policy_doc["candidate_pool"]
    alias_policy = policy_doc["identity_alias_policy"]
    start_utc = selection["development_start_utc"]
    end_utc = selection["development_end_exclusive_utc"]
    minimum_articles = int(selection["minimum_development_articles"])

    conn = sqlite3.connect(news_db)
    try:
        candidate_rows = conn.execute(
            """
            SELECT ticker, COUNT(*) AS article_count
            FROM articles
            WHERE ts_utc >= ? AND ts_utc < ?
            GROUP BY ticker
            HAVING COUNT(*) >= ?
            ORDER BY article_count DESC, ticker ASC
            """,
            (start_utc, end_utc, minimum_articles),
        ).fetchall()

        provisional: dict[str, dict[str, object]] = {}
        for rank, (ticker, article_count) in enumerate(candidate_rows, start=1):
            ticker = str(ticker)
            if ticker in LEGACY_ISSUERS:
                aliases = _legacy_aliases(ticker)
                reasons: list[str] = []
                identity_source = "legacy_D014_D016_hand_reviewed"
            else:
                counts, forms = _anchor_alias_counts(
                    conn,
                    ticker=ticker,
                    start_utc=start_utc,
                    end_utc=end_utc,
                    markets=alias_policy["supported_parenthetical_markets"],
                )
                aliases, reasons = _automatic_alias_family(counts, forms, alias_policy)
                identity_source = "fnspid_development_parenthetical_anchor"
            provisional[ticker] = {
                "rank_by_development_articles": rank,
                "ticker": ticker,
                "development_article_count": int(article_count),
                "identity_source": identity_source,
                "aliases": aliases,
                "exclusion_reasons": reasons,
            }
    finally:
        conn.close()

    alias_owners: dict[str, set[str]] = defaultdict(set)
    for ticker, entry in provisional.items():
        if entry["exclusion_reasons"]:
            continue
        for alias in entry["aliases"]:
            alias_owners[str(alias["normalized"])].add(ticker)
    collisions = {
        alias: sorted(owners)
        for alias, owners in alias_owners.items()
        if len(owners) > 1
    }

    entries: dict[str, dict[str, object]] = {}
    raw_candidates: list[dict[str, object]] = []
    eligible_tickers: list[str] = []
    exclusion_summary: Counter[str] = Counter()

    for ticker, entry in provisional.items():
        reasons = list(entry["exclusion_reasons"])
        safe_aliases = [
            alias
            for alias in entry["aliases"]
            if str(alias["normalized"]) not in collisions
        ]
        if not reasons and not safe_aliases:
            reasons.append("all_aliases_collide")
        if (
            not reasons
            and ticker not in LEGACY_ISSUERS
            and alias_policy.get("require_multiword_family", True)
            and not any(int(alias["token_count"]) > 1 for alias in safe_aliases)
        ):
            reasons.append("collision_removed_multiword_family")

        eligible = not reasons
        if eligible:
            eligible_tickers.append(ticker)
            entries[ticker] = {
                **entry,
                "registry_eligible": True,
                "aliases": safe_aliases,
            }
        else:
            for reason in reasons:
                exclusion_summary[reason] += 1

        raw_candidates.append(
            {
                "rank_by_development_articles": entry["rank_by_development_articles"],
                "ticker": ticker,
                "development_article_count": entry["development_article_count"],
                "registry_eligible": eligible,
                "exclusion_reasons": reasons,
            }
        )

    source_manifest = Path(selection["source_manifest"])
    ingestion_manifest = Path(selection["ingestion_manifest"])
    payload: dict[str, object] = {
        "schema_version": 1,
        "experiment": policy_doc["experiment"],
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "state": policy_doc["state"],
        "purpose": "Frozen broader development-only issuer candidate pool and scalable alias registry produced before broad GDELT coverage inspection.",
        "not_a_benchmark": True,
        "policy_path": str(policy_path.as_posix()),
        "policy_sha256": sha256_file(policy_path),
        "source_provenance": {
            "fnspid_source_manifest": str(source_manifest.as_posix()),
            "fnspid_source_manifest_sha256": sha256_file(source_manifest),
            "fnspid_ingestion_manifest": str(ingestion_manifest.as_posix()),
            "fnspid_ingestion_manifest_sha256": sha256_file(ingestion_manifest),
            "development_start_utc": start_utc,
            "development_end_exclusive_utc": end_utc,
            "minimum_development_articles": minimum_articles,
        },
        "identity_status": "development_anchor_candidate_identity_not_final_ticker_to_CIK_freeze",
        "raw_candidate_count": len(raw_candidates),
        "registry_eligible_count": len(eligible_tickers),
        "registry_eligible_tickers_ranked": eligible_tickers,
        "legacy_guard_tickers": sorted(
            set(eligible_tickers).intersection(LEGACY_ISSUERS)
        ),
        "collision_aliases": collisions,
        "exclusion_summary": dict(sorted(exclusion_summary.items())),
        "raw_candidates": raw_candidates,
        "entries": entries,
        "selection_effect_of_later_periods": "none",
        "evidence_sha256": _canonical_evidence_digest(raw_candidates, entries),
        "interpretation_limit": policy_doc["interpretation_limit"],
    }
    write_json_atomic(output_path, payload)
    return payload


def build_broad_qualification_config(
    *,
    d016_config_path: Path,
    policy_path: Path,
    registry_path: Path,
    output_path: Path,
) -> dict[str, object]:
    frozen = json.loads(d016_config_path.read_text(encoding="utf-8"))
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    tickers = list(registry["registry_eligible_tickers_ranked"])
    payload = {
        "schema_version": 1,
        "experiment": frozen["experiment"],
        "state": frozen["state"],
        "decision_refs": ["D-013", "D-014", "D-015", "D-016"],
        "purpose": "Broad development-only GDELT qualification using the already-frozen D-016 calendar, topicality contract, gates, and missing-bin semantics.",
        "candidate_pool": {
            "kind": policy["name"],
            "tickers": tickers,
            "final_universe": False,
            "target_universe_size": 100,
            "alias_registry_path": str(registry_path.as_posix()),
            "alias_registry_sha256": sha256_file(registry_path),
            "policy_path": str(policy_path.as_posix()),
            "policy_sha256": sha256_file(policy_path),
            "identity_status": registry["identity_status"],
            "note": "Pool and aliases are development-only and frozen before GDELT coverage inspection; this is not the final ticker-to-CIK universe."
        },
        "development_calendar": frozen["development_calendar"],
        "topicality_contract": frozen["topicality_contract"],
        "qualification_rule": frozen["qualification_rule"],
        "drift_validation": frozen["drift_validation"],
        "missing_bin_policy": frozen["missing_bin_policy"],
        "frozen_D016_config_path": str(d016_config_path.as_posix()),
        "frozen_D016_config_sha256": sha256_file(d016_config_path),
    }
    write_json_atomic(output_path, payload)
    return payload


class RegistryMatcher:
    def __init__(self, registry: dict, tickers: Iterable[str]):
        self.tickers = set(tickers)
        entries = registry["entries"]
        self.legacy_tickers = self.tickers.intersection(LEGACY_ISSUERS)
        self.org_index: dict[str, set[str]] = defaultdict(set)
        self.title_single_index: dict[str, set[str]] = defaultdict(set)
        self.title_multi_index: dict[int, dict[str, set[str]]] = defaultdict(
            lambda: defaultdict(set)
        )
        self.path_multi_index: dict[int, dict[str, set[str]]] = defaultdict(
            lambda: defaultdict(set)
        )

        for ticker in self.tickers - self.legacy_tickers:
            entry = entries.get(ticker)
            if not entry or not entry.get("registry_eligible"):
                continue
            for alias in entry["aliases"]:
                normalized = str(alias["normalized"])
                token_count = int(alias["token_count"])
                if alias.get("organization_exact"):
                    self.org_index[normalized].add(ticker)
                if token_count == 1:
                    if alias.get("title_surface") == "case_sensitive_token_boundary":
                        self.title_single_index[str(alias["text"])].add(ticker)
                else:
                    self.title_multi_index[token_count][normalized].add(ticker)
                    if alias.get("url_path_surface"):
                        self.path_multi_index[token_count][normalized].add(ticker)

    @staticmethod
    def _phrase_hits(
        normalized_text: str,
        index: dict[int, dict[str, set[str]]],
    ) -> set[str]:
        tokens = normalized_text.split()
        hits: set[str] = set()
        for size, phrases in index.items():
            if size > len(tokens):
                continue
            for offset in range(0, len(tokens) - size + 1):
                phrase = " ".join(tokens[offset : offset + size])
                owners = phrases.get(phrase)
                if owners:
                    hits.update(owners)
        return hits

    def association_hits(
        self,
        org_names: Iterable[str],
        title: str,
        url: str,
    ) -> tuple[set[str], set[str]]:
        org_hits: set[str] = set()
        surface_hits: set[str] = set()

        if self.legacy_tickers:
            legacy_org, legacy_surface = legacy_association_hits(org_names, title, url)
            org_hits.update(legacy_org.intersection(self.legacy_tickers))
            surface_hits.update(legacy_surface.intersection(self.legacy_tickers))

        for name in org_names:
            owners = self.org_index.get(normalize(name))
            if owners:
                org_hits.update(owners)

        title_normalized = normalize(title)
        path_normalized = normalize(urllib.parse.unquote(urllib.parse.urlsplit(url or "").path))
        surface_hits.update(self._phrase_hits(title_normalized, self.title_multi_index))
        surface_hits.update(self._phrase_hits(path_normalized, self.path_multi_index))

        if self.title_single_index:
            raw_tokens = set(TOKEN_RE.findall(title or ""))
            for token in raw_tokens:
                owners = self.title_single_index.get(token)
                if owners:
                    surface_hits.update(owners)

        return org_hits.intersection(self.tickers), surface_hits.intersection(self.tickers)


def load_registry(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("unsupported registry schema")
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build LAB-001 broad development-only GDELT issuer registry"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build")
    build.add_argument("--news-db", type=Path, required=True)
    build.add_argument("--policy", type=Path, required=True)
    build.add_argument("--output", type=Path, required=True)

    config = sub.add_parser("build-config")
    config.add_argument("--d016-config", type=Path, required=True)
    config.add_argument("--policy", type=Path, required=True)
    config.add_argument("--registry", type=Path, required=True)
    config.add_argument("--output", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "build":
        payload = build_registry_manifest(
            news_db=args.news_db,
            policy_path=args.policy,
            output_path=args.output,
        )
        print(
            json.dumps(
                {
                    "raw_candidate_count": payload["raw_candidate_count"],
                    "registry_eligible_count": payload["registry_eligible_count"],
                    "collision_aliases": len(payload["collision_aliases"]),
                },
                indent=2,
            )
        )
        return 0

    payload = build_broad_qualification_config(
        d016_config_path=args.d016_config,
        policy_path=args.policy,
        registry_path=args.registry,
        output_path=args.output,
    )
    print(
        json.dumps(
            {
                "candidate_count": len(payload["candidate_pool"]["tickers"]),
                "alias_registry_sha256": payload["candidate_pool"]["alias_registry_sha256"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
