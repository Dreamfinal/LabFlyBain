from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from typing import Iterable


@dataclass(frozen=True)
class TickerMapping:
    ticker: str
    cik: str
    company_name: str
    exchange: str
    match_kind: str = "exact"


@dataclass(frozen=True)
class UniverseIssuer:
    rank: int
    ticker: str
    cik: str
    entity_id: str
    company_name: str
    exchange: str
    development_article_count: int
    qualifying_event_count_through_2021: int


def normalize_cik(value: int | str) -> str:
    return f"{int(value):010d}"


def entity_id_for_cik(cik: str) -> str:
    digest = hashlib.sha256(f"LAB-001-market-loom\0{normalize_cik(cik)}".encode("utf-8")).hexdigest()
    return f"E{digest[:16]}"


def _alias_key(ticker: str) -> str:
    return ticker.strip().upper().replace(".", "-")


def is_nyse_or_nasdaq(exchange: str) -> bool:
    normalized = (exchange or "").strip().lower()
    return normalized == "nyse" or normalized.startswith("nasdaq")


def parse_ticker_exchange_payload(payload: dict) -> list[TickerMapping]:
    fields = payload.get("fields")
    data = payload.get("data")
    if not isinstance(fields, list) or not isinstance(data, list):
        raise ValueError("unexpected SEC company_tickers_exchange.json structure")
    index = {name: pos for pos, name in enumerate(fields)}
    required = {"cik", "name", "ticker", "exchange"}
    missing = required.difference(index)
    if missing:
        raise ValueError(f"SEC ticker payload missing fields: {sorted(missing)}")
    rows: list[TickerMapping] = []
    for raw in data:
        ticker = str(raw[index["ticker"]] or "").strip().upper()
        if not ticker:
            continue
        rows.append(
            TickerMapping(
                ticker=ticker,
                cik=normalize_cik(raw[index["cik"]]),
                company_name=str(raw[index["name"]] or "").strip(),
                exchange=str(raw[index["exchange"]] or "").strip(),
            )
        )
    return rows


def build_mapping_index(rows: Iterable[TickerMapping]) -> tuple[dict[str, TickerMapping], set[str]]:
    exact_groups: dict[str, list[TickerMapping]] = {}
    alias_groups: dict[str, list[TickerMapping]] = {}
    for row in rows:
        exact_groups.setdefault(row.ticker, []).append(row)
        alias_groups.setdefault(_alias_key(row.ticker), []).append(row)

    index: dict[str, TickerMapping] = {}
    ambiguous: set[str] = set()
    for ticker, group in exact_groups.items():
        unique_ciks = {normalize_cik(row.cik) for row in group}
        if len(unique_ciks) == 1:
            row = group[0]
            index[ticker] = TickerMapping(
                ticker=row.ticker,
                cik=normalize_cik(row.cik),
                company_name=row.company_name,
                exchange=row.exchange,
                match_kind=row.match_kind,
            )
        else:
            ambiguous.add(ticker)

    for alias, group in alias_groups.items():
        unique_ciks = {normalize_cik(row.cik) for row in group}
        if len(unique_ciks) != 1:
            if alias not in index:
                ambiguous.add(alias)
            continue
        if alias not in index:
            row = group[0]
            index[alias] = TickerMapping(
                ticker=row.ticker,
                cik=normalize_cik(row.cik),
                company_name=row.company_name,
                exchange=row.exchange,
                match_kind="dot_hyphen_alias",
            )
    return index, ambiguous


def resolve_ticker(
    source_ticker: str, index: dict[str, TickerMapping], ambiguous: set[str]
) -> TickerMapping | None:
    exact = source_ticker.strip().upper()
    if exact in index:
        return index[exact]
    if exact in ambiguous:
        return None
    alias = _alias_key(exact)
    if alias in ambiguous:
        return None
    return index.get(alias)


def select_universe(
    article_counts: dict[str, int],
    mappings: dict[str, TickerMapping],
    event_counts: dict[str, int],
    *,
    issuer_count: int = 100,
    minimum_articles: int = 500,
    minimum_events: int = 12,
) -> list[UniverseIssuer]:
    eligible: list[tuple[int, str, TickerMapping, int]] = []
    for ticker, count in article_counts.items():
        if count < minimum_articles:
            continue
        mapping = mappings.get(ticker)
        if mapping is None or not is_nyse_or_nasdaq(mapping.exchange):
            continue
        normalized_cik = normalize_cik(mapping.cik)
        event_count = int(event_counts.get(normalized_cik, 0))
        if event_count < minimum_events:
            continue
        eligible.append((count, ticker, mapping, event_count))
    eligible.sort(key=lambda item: (-item[0], item[1]))
    if len(eligible) < issuer_count:
        raise ValueError(
            f"only {len(eligible)} issuers satisfy frozen selection rule; need {issuer_count}"
        )
    result: list[UniverseIssuer] = []
    for rank, (count, ticker, mapping, event_count) in enumerate(eligible[:issuer_count], start=1):
        normalized_cik = normalize_cik(mapping.cik)
        result.append(
            UniverseIssuer(
                rank=rank,
                ticker=ticker,
                cik=normalized_cik,
                entity_id=entity_id_for_cik(normalized_cik),
                company_name=mapping.company_name,
                exchange=mapping.exchange,
                development_article_count=count,
                qualifying_event_count_through_2021=event_count,
            )
        )
    return result


def universe_rows(issuers: list[UniverseIssuer]) -> list[dict]:
    return [asdict(issuer) for issuer in issuers]
