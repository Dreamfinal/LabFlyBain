from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


EDGAR_STANDARD = timezone(timedelta(hours=-5))
EDGAR_DAYLIGHT = timezone(timedelta(hours=-4))
ACCEPTANCE_RE = re.compile(r"<ACCEPTANCE-DATETIME>\s*(\d{14})", re.IGNORECASE)


@dataclass(frozen=True, order=True)
class FilingEvent:
    accepted_utc: datetime
    cik: str
    accession: str
    items: tuple[str, ...]


@dataclass(frozen=True)
class MergedEvent:
    cik: str
    t0_utc: datetime
    accessions: tuple[str, ...]
    items: tuple[str, ...]


def parse_sec_json_datetime(value: str) -> datetime:
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is None:
        raise ValueError(f"SEC JSON acceptance time lacks timezone: {value}")
    return dt.astimezone(timezone.utc)


def _first_sunday(year: int, month: int) -> datetime:
    first = datetime(year, month, 1)
    days_until_sunday = (6 - first.weekday()) % 7
    return first + timedelta(days=days_until_sunday)


def _edgar_eastern_offset(local_naive: datetime) -> timezone:
    # LAB-001 covers 2018-2023, when U.S. DST runs from 02:00 on the
    # second Sunday in March to 02:00 on the first Sunday in November.
    march_first_sunday = _first_sunday(local_naive.year, 3)
    dst_start = march_first_sunday + timedelta(days=7, hours=2)
    november_first_sunday = _first_sunday(local_naive.year, 11)
    dst_end = november_first_sunday + timedelta(hours=2)
    return EDGAR_DAYLIGHT if dst_start <= local_naive < dst_end else EDGAR_STANDARD


def parse_acceptance_datetime_header(text: str) -> datetime:
    match = ACCEPTANCE_RE.search(text)
    if not match:
        raise ValueError("complete submission header lacks ACCEPTANCE-DATETIME")
    local_naive = datetime.strptime(match.group(1), "%Y%m%d%H%M%S")
    local = local_naive.replace(tzinfo=_edgar_eastern_offset(local_naive))
    return local.astimezone(timezone.utc)


def parse_items(raw: str | None) -> tuple[str, ...]:
    if not raw:
        return ()
    return tuple(sorted({part.strip() for part in raw.split(",") if part.strip()}))


def is_qualifying_8k(form: str, items: tuple[str, ...], qualifying_items: set[str]) -> bool:
    return form.strip().upper() == "8-K" and bool(qualifying_items.intersection(items))


def merge_filing_events(events: list[FilingEvent], merge_hours: int = 6) -> list[MergedEvent]:
    if not events:
        return []
    ordered = sorted(events, key=lambda item: (item.cik, item.accepted_utc, item.accession))
    merged: list[MergedEvent] = []
    current: list[FilingEvent] = []

    def flush(group: list[FilingEvent]) -> None:
        if not group:
            return
        merged.append(
            MergedEvent(
                cik=group[0].cik,
                t0_utc=group[0].accepted_utc,
                accessions=tuple(item.accession for item in group),
                items=tuple(sorted({code for item in group for code in item.items})),
            )
        )

    for event in ordered:
        if not current:
            current = [event]
            continue
        anchor = current[0]
        same_cik = event.cik == anchor.cik
        within_anchor = event.accepted_utc - anchor.accepted_utc <= timedelta(hours=merge_hours)
        if same_cik and within_anchor:
            current.append(event)
        else:
            flush(current)
            current = [event]
    flush(current)
    return merged
