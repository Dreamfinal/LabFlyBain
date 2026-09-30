from __future__ import annotations

import csv
import hashlib
import re
import sqlite3
import sys
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
SPACE_RE = re.compile(r"\s+")
TICKER_DOLLAR_RE = re.compile(r"\$(?=[^\s])")


@dataclass(frozen=True)
class NewsArticle:
    headline_id: str
    timestamp_utc: datetime
    ticker: str
    title: str
    url: str
    publisher: str


def _raise_csv_field_limit() -> None:
    limit = sys.maxsize
    while True:
        try:
            csv.field_size_limit(limit)
            return
        except OverflowError:
            limit //= 10


def parse_fnspid_timestamp(value: str) -> datetime:
    cleaned = value.strip()
    if cleaned.endswith(" UTC"):
        cleaned = cleaned[:-4]
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _strip_non_alphanumeric_punctuation(text: str) -> str:
    chars: list[str] = []
    length = len(text)
    for index, char in enumerate(text):
        if char.isalnum() or char.isspace():
            chars.append(char)
            continue
        if char == "'":
            previous_is_alnum = index > 0 and text[index - 1].isalnum()
            next_is_alnum = index + 1 < length and text[index + 1].isalnum()
            if previous_is_alnum and next_is_alnum:
                chars.append(char)
                continue
        chars.append(" ")
    return "".join(chars)


def normalize_headline(value: str) -> str:
    text = unicodedata.normalize("NFKC", value or "").lower()
    text = URL_RE.sub(" ", text)
    text = TICKER_DOLLAR_RE.sub(" ", text)
    text = _strip_non_alphanumeric_punctuation(text)
    return SPACE_RE.sub(" ", text).strip()


def token_trigrams(normalized: str) -> frozenset[tuple[str, str, str]]:
    tokens = normalized.split()
    return (
        frozenset(zip(tokens, tokens[1:], tokens[2:]))
        if len(tokens) >= 3
        else frozenset()
    )


def jaccard(left: frozenset, right: frozenset) -> float:
    if not left and not right:
        return 0.0
    union = left | right
    return len(left & right) / len(union) if union else 0.0


def headline_id(
    source_row: int, timestamp_utc: datetime, ticker: str, title: str, url: str
) -> str:
    ts = timestamp_utc.astimezone(timezone.utc)
    time_key = ts.strftime("%Y%m%dT%H%M%S%fZ")
    stable = f"{source_row}\0{ts.isoformat()}\0{ticker}\0{title}\0{url}"
    suffix = hashlib.sha256(stable.encode("utf-8", errors="replace")).hexdigest()[:12]
    return f"{time_key}-{source_row:012d}-{suffix}"


def create_news_db(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA temp_store=MEMORY")
    conn.execute("PRAGMA cache_size=-131072")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS articles (
            source_row INTEGER NOT NULL,
            headline_id TEXT NOT NULL PRIMARY KEY,
            ts_utc TEXT NOT NULL,
            ticker TEXT NOT NULL,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            publisher TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ingestion_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        """
    )
    return conn


def ingest_fnspid_csv(
    csv_path: Path,
    db_path: Path,
    *,
    start_utc: datetime,
    end_utc: datetime,
    batch_size: int = 10_000,
) -> dict[str, int]:
    if start_utc.tzinfo is None or end_utc.tzinfo is None:
        raise ValueError("ingestion bounds must be timezone-aware")
    _raise_csv_field_limit()
    conn = create_news_db(db_path)
    stats = {
        "rows_seen": 0,
        "rows_kept": 0,
        "rows_bad_timestamp": 0,
        "rows_missing_key": 0,
    }
    batch: list[tuple] = []
    try:
        with csv_path.open(
            "r", encoding="utf-8-sig", newline="", errors="replace"
        ) as handle:
            reader = csv.DictReader(handle)
            required = {"Date", "Article_title", "Stock_symbol", "Url", "Publisher"}
            missing = required.difference(reader.fieldnames or [])
            if missing:
                raise ValueError(f"FNSPID CSV missing required columns: {sorted(missing)}")
            for source_row, row in enumerate(reader, start=2):
                stats["rows_seen"] += 1
                try:
                    ts = parse_fnspid_timestamp(row.get("Date", ""))
                except (TypeError, ValueError):
                    stats["rows_bad_timestamp"] += 1
                    continue
                if not (start_utc <= ts < end_utc):
                    continue
                ticker = (row.get("Stock_symbol") or "").strip().upper()
                title = (row.get("Article_title") or "").strip()
                url = (row.get("Url") or "").strip()
                publisher = (row.get("Publisher") or "").strip()
                if not ticker or not title:
                    stats["rows_missing_key"] += 1
                    continue
                hid = headline_id(source_row, ts, ticker, title, url)
                batch.append(
                    (source_row, hid, ts.isoformat(), ticker, title, url, publisher)
                )
                if len(batch) >= batch_size:
                    conn.executemany(
                        "INSERT OR IGNORE INTO articles VALUES (?, ?, ?, ?, ?, ?, ?)",
                        batch,
                    )
                    stats["rows_kept"] += len(batch)
                    batch.clear()
                    conn.commit()
            if batch:
                conn.executemany(
                    "INSERT OR IGNORE INTO articles VALUES (?, ?, ?, ?, ?, ?, ?)",
                    batch,
                )
                stats["rows_kept"] += len(batch)
                conn.commit()

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_ticker_ts ON articles(ticker, ts_utc)"
        )
        conn.executemany(
            "INSERT OR REPLACE INTO ingestion_meta(key, value) VALUES (?, ?)",
            [(key, str(value)) for key, value in stats.items()],
        )
        conn.commit()
        return stats
    finally:
        conn.close()


def iter_articles(
    conn: sqlite3.Connection,
    ticker: str,
    start_utc: datetime,
    end_utc: datetime,
) -> Iterator[NewsArticle]:
    rows = conn.execute(
        """
        SELECT headline_id, ts_utc, ticker, title, url, publisher
        FROM articles
        WHERE ticker = ? AND ts_utc >= ? AND ts_utc < ?
        ORDER BY ts_utc ASC, headline_id ASC
        """,
        (ticker.upper(), start_utc.isoformat(), end_utc.isoformat()),
    )
    for row in rows:
        yield NewsArticle(
            headline_id=row[0],
            timestamp_utc=datetime.fromisoformat(row[1]).astimezone(timezone.utc),
            ticker=row[2],
            title=row[3],
            url=row[4],
            publisher=row[5],
        )


def development_article_counts(
    conn: sqlite3.Connection, start_utc: datetime, end_utc: datetime
) -> dict[str, int]:
    rows = conn.execute(
        """
        SELECT ticker, COUNT(*) FROM articles
        WHERE ts_utc >= ? AND ts_utc < ?
        GROUP BY ticker
        """,
        (start_utc.isoformat(), end_utc.isoformat()),
    )
    return {ticker: int(count) for ticker, count in rows}
