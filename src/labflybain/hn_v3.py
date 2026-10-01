from __future__ import annotations

import json
import sqlite3
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

from .common import canonical_json_sha256


HN_API_BASE = "https://hacker-news.firebaseio.com/v0"
HN_USER_AGENT = "LabFlyBain-Protocol-v3/1.0"
MAX_NEW_IDS_PER_POLL = 5000
HOLE_RETRY = timedelta(minutes=10)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return value.astimezone(timezone.utc)


def _iso(value: datetime) -> str:
    return _as_utc(value).isoformat()


def _parse_iso(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return _as_utc(parsed)


class HackerNewsClientV3:
    def __init__(
        self,
        *,
        api_base: str = HN_API_BASE,
        timeout: int = 30,
        user_agent: str = HN_USER_AGENT,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.timeout = timeout
        self.user_agent = user_agent

    def _get_json(self, path: str) -> Any:
        request = urllib.request.Request(
            f"{self.api_base}/{path.lstrip('/')}",
            headers={"User-Agent": self.user_agent},
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.load(response)

    def maxitem(self) -> int:
        value = self._get_json("maxitem.json")
        return int(value)

    def item(self, item_id: int) -> dict[str, object] | None:
        value = self._get_json(f"item/{int(item_id)}.json")
        if value is None:
            return None
        if not isinstance(value, dict):
            raise ValueError(f"unexpected Hacker News item payload for id {item_id}")
        return value


def sanitize_hn_item(
    item: dict[str, object],
    *,
    first_observed_at_utc: datetime,
) -> dict[str, object]:
    item_id = int(item["id"])
    created_raw = item.get("time")
    created_at = (
        datetime.fromtimestamp(int(created_raw), timezone.utc).isoformat()
        if created_raw is not None
        else None
    )
    payload: dict[str, object] = {
        "item_id": item_id,
        "first_observed_at_utc": _iso(first_observed_at_utc),
        "created_at_utc": created_at,
        "item_type": str(item.get("type") or ""),
        "author_id": str(item.get("by") or ""),
        "title_first_seen": str(item.get("title") or ""),
        "text_first_seen": str(item.get("text") or ""),
        "url_first_seen": str(item.get("url") or ""),
        "parent_id": int(item["parent"]) if item.get("parent") is not None else None,
        "dead_first_seen": bool(item.get("dead", False)),
        "deleted_first_seen": bool(item.get("deleted", False)),
    }
    payload["payload_sha256"] = canonical_json_sha256(payload)
    return payload


@dataclass(frozen=True)
class HNPollResultV3:
    prior_cursor: int
    observed_maxitem: int
    ids_attempted: int
    rows_inserted: int
    unresolved_holes: int
    expired_holes: int
    poll_start_utc: datetime
    poll_end_utc: datetime

    def as_dict(self) -> dict[str, object]:
        return {
            "prior_cursor": self.prior_cursor,
            "observed_maxitem": self.observed_maxitem,
            "ids_attempted": self.ids_attempted,
            "rows_inserted": self.rows_inserted,
            "unresolved_holes": self.unresolved_holes,
            "expired_holes": self.expired_holes,
            "poll_start_utc": self.poll_start_utc.isoformat(),
            "poll_end_utc": self.poll_end_utc.isoformat(),
        }


class HNFirstObservedStoreV3:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self._initialize_schema()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "HNFirstObservedStoreV3":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def _initialize_schema(self) -> None:
        self.conn.executescript(
            """
            PRAGMA journal_mode=WAL;
            PRAGMA synchronous=FULL;

            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS items (
                item_id INTEGER PRIMARY KEY,
                first_observed_at_utc TEXT NOT NULL,
                created_at_utc TEXT,
                item_type TEXT NOT NULL,
                author_id TEXT NOT NULL,
                title_first_seen TEXT NOT NULL,
                text_first_seen TEXT NOT NULL,
                url_first_seen TEXT NOT NULL,
                parent_id INTEGER,
                dead_first_seen INTEGER NOT NULL CHECK (dead_first_seen IN (0,1)),
                deleted_first_seen INTEGER NOT NULL CHECK (deleted_first_seen IN (0,1)),
                payload_sha256 TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS holes (
                item_id INTEGER PRIMARY KEY,
                first_missing_at_utc TEXT NOT NULL,
                last_attempt_at_utc TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('pending','resolved','expired')),
                resolved_at_utc TEXT
            );

            CREATE TABLE IF NOT EXISTS polls (
                poll_id INTEGER PRIMARY KEY AUTOINCREMENT,
                poll_start_utc TEXT NOT NULL,
                poll_end_utc TEXT NOT NULL,
                prior_cursor INTEGER,
                observed_maxitem INTEGER,
                ids_attempted INTEGER NOT NULL,
                rows_inserted INTEGER NOT NULL,
                unresolved_holes INTEGER NOT NULL,
                status TEXT NOT NULL,
                error TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    def _get_meta(self, key: str) -> str | None:
        row = self.conn.execute(
            "SELECT value FROM meta WHERE key = ?",
            (key,),
        ).fetchone()
        return str(row["value"]) if row else None

    def _set_meta(self, key: str, value: str) -> None:
        self.conn.execute(
            """
            INSERT INTO meta(key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )

    def is_initialized(self) -> bool:
        return self._get_meta("cursor") is not None

    def cursor(self) -> int | None:
        value = self._get_meta("cursor")
        return int(value) if value is not None else None

    def initialized_at(self) -> datetime | None:
        value = self._get_meta("initialized_at_utc")
        return _parse_iso(value) if value else None

    def initialize_cursor(
        self,
        maxitem: int,
        *,
        initialized_at_utc: datetime | None = None,
    ) -> dict[str, object]:
        existing = self.cursor()
        if existing is not None:
            return {
                "status": "already_initialized",
                "cursor": existing,
                "initialized_at_utc": self._get_meta("initialized_at_utc"),
            }
        observed = _as_utc(initialized_at_utc or _utc_now())
        self._set_meta("cursor", str(int(maxitem)))
        self._set_meta("initialized_at_utc", observed.isoformat())
        self.conn.commit()
        return {
            "status": "initialized",
            "cursor": int(maxitem),
            "initialized_at_utc": observed.isoformat(),
            "backfilled_ids": 0,
        }

    def _insert_first_observed(
        self,
        item: dict[str, object],
        *,
        observed_at_utc: datetime,
    ) -> bool:
        payload = sanitize_hn_item(item, first_observed_at_utc=observed_at_utc)
        cursor = self.conn.execute(
            """
            INSERT OR IGNORE INTO items(
                item_id,
                first_observed_at_utc,
                created_at_utc,
                item_type,
                author_id,
                title_first_seen,
                text_first_seen,
                url_first_seen,
                parent_id,
                dead_first_seen,
                deleted_first_seen,
                payload_sha256
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["item_id"],
                payload["first_observed_at_utc"],
                payload["created_at_utc"],
                payload["item_type"],
                payload["author_id"],
                payload["title_first_seen"],
                payload["text_first_seen"],
                payload["url_first_seen"],
                payload["parent_id"],
                int(bool(payload["dead_first_seen"])),
                int(bool(payload["deleted_first_seen"])),
                payload["payload_sha256"],
            ),
        )
        return bool(cursor.rowcount)

    def _mark_hole(
        self,
        item_id: int,
        *,
        observed_at_utc: datetime,
    ) -> None:
        stamp = _iso(observed_at_utc)
        self.conn.execute(
            """
            INSERT INTO holes(
                item_id,
                first_missing_at_utc,
                last_attempt_at_utc,
                status,
                resolved_at_utc
            ) VALUES (?, ?, ?, 'pending', NULL)
            ON CONFLICT(item_id) DO UPDATE SET
                last_attempt_at_utc = excluded.last_attempt_at_utc
            WHERE holes.status = 'pending'
            """,
            (int(item_id), stamp, stamp),
        )

    def _resolve_hole(
        self,
        item_id: int,
        *,
        resolved_at_utc: datetime,
    ) -> None:
        self.conn.execute(
            """
            UPDATE holes
            SET status = 'resolved',
                resolved_at_utc = ?,
                last_attempt_at_utc = ?
            WHERE item_id = ? AND status != 'resolved'
            """,
            (_iso(resolved_at_utc), _iso(resolved_at_utc), int(item_id)),
        )

    def _expire_old_holes(self, *, now_utc: datetime) -> int:
        threshold = _as_utc(now_utc) - HOLE_RETRY
        cursor = self.conn.execute(
            """
            UPDATE holes
            SET status = 'expired',
                last_attempt_at_utc = ?
            WHERE status = 'pending'
              AND first_missing_at_utc < ?
            """,
            (_iso(now_utc), threshold.isoformat()),
        )
        return int(cursor.rowcount)

    def _pending_hole_ids(self, *, now_utc: datetime) -> tuple[int, ...]:
        threshold = _as_utc(now_utc) - HOLE_RETRY
        rows = self.conn.execute(
            """
            SELECT item_id
            FROM holes
            WHERE status = 'pending'
              AND first_missing_at_utc >= ?
            ORDER BY item_id
            """,
            (threshold.isoformat(),),
        ).fetchall()
        return tuple(int(row["item_id"]) for row in rows)

    def hole_counts(self) -> dict[str, int]:
        rows = self.conn.execute(
            "SELECT status, COUNT(*) AS n FROM holes GROUP BY status"
        ).fetchall()
        counts = {"pending": 0, "resolved": 0, "expired": 0}
        for row in rows:
            counts[str(row["status"])] = int(row["n"])
        return counts

    def item_count(self) -> int:
        return int(
            self.conn.execute("SELECT COUNT(*) AS n FROM items").fetchone()["n"]
        )

    def poll_count(self) -> int:
        return int(
            self.conn.execute("SELECT COUNT(*) AS n FROM polls").fetchone()["n"]
        )

    def iter_items(
        self,
        *,
        start_utc: datetime | None = None,
        end_exclusive_utc: datetime | None = None,
    ) -> Iterable[dict[str, object]]:
        clauses: list[str] = []
        params: list[object] = []
        if start_utc is not None:
            clauses.append("first_observed_at_utc >= ?")
            params.append(_iso(start_utc))
        if end_exclusive_utc is not None:
            clauses.append("first_observed_at_utc < ?")
            params.append(_iso(end_exclusive_utc))
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self.conn.execute(
            f"""
            SELECT
                item_id,
                first_observed_at_utc,
                created_at_utc,
                item_type,
                author_id,
                title_first_seen,
                text_first_seen,
                url_first_seen,
                parent_id,
                dead_first_seen,
                deleted_first_seen,
                payload_sha256
            FROM items
            {where}
            ORDER BY first_observed_at_utc, item_id
            """,
            tuple(params),
        )
        for row in rows:
            yield {
                "item_id": int(row["item_id"]),
                "first_observed_at_utc": str(row["first_observed_at_utc"]),
                "created_at_utc": row["created_at_utc"],
                "item_type": str(row["item_type"]),
                "author_id": str(row["author_id"]),
                "title_first_seen": str(row["title_first_seen"]),
                "text_first_seen": str(row["text_first_seen"]),
                "url_first_seen": str(row["url_first_seen"]),
                "parent_id": row["parent_id"],
                "dead_first_seen": bool(row["dead_first_seen"]),
                "deleted_first_seen": bool(row["deleted_first_seen"]),
                "payload_sha256": str(row["payload_sha256"]),
            }

    def validate_items(self) -> dict[str, object]:
        errors: list[str] = []
        columns = {
            str(row["name"])
            for row in self.conn.execute("PRAGMA table_info(items)").fetchall()
        }
        prohibited = {
            "score",
            "descendants",
            "top_rank",
            "best_rank",
            "front_page_rank",
        }
        leaked = sorted(columns & prohibited)
        if leaked:
            errors.append(f"prohibited causal HN columns present: {leaked}")

        checked = 0
        for item in self.iter_items():
            checked += 1
            stored_hash = str(item.pop("payload_sha256"))
            recomputed = canonical_json_sha256(item)
            if stored_hash != recomputed:
                errors.append(
                    f"payload hash mismatch for HN item {item['item_id']}"
                )
        return {
            "valid": not errors,
            "items_checked": checked,
            "errors": errors,
        }

    def _record_poll(
        self,
        *,
        poll_start_utc: datetime,
        poll_end_utc: datetime,
        prior_cursor: int | None,
        observed_maxitem: int | None,
        ids_attempted: int,
        rows_inserted: int,
        unresolved_holes: int,
        status: str,
        error: str = "",
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO polls(
                poll_start_utc,
                poll_end_utc,
                prior_cursor,
                observed_maxitem,
                ids_attempted,
                rows_inserted,
                unresolved_holes,
                status,
                error
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _iso(poll_start_utc),
                _iso(poll_end_utc),
                prior_cursor,
                observed_maxitem,
                ids_attempted,
                rows_inserted,
                unresolved_holes,
                status,
                error,
            ),
        )
        self.conn.commit()

    def poll_once(
        self,
        client: HackerNewsClientV3,
        *,
        observed_at_utc: datetime | None = None,
    ) -> HNPollResultV3:
        poll_start = _as_utc(observed_at_utc or _utc_now())
        prior_cursor = self.cursor()
        if prior_cursor is None:
            raise RuntimeError("HN store is not initialized; run hn-init first")

        observed_maxitem: int | None = None
        ids_attempted = 0
        rows_inserted = 0
        try:
            observed_maxitem = client.maxitem()
            if observed_maxitem < prior_cursor:
                raise RuntimeError(
                    "HN maxitem moved below the prospective cursor; fail closed"
                )
            new_count = observed_maxitem - prior_cursor
            if new_count > MAX_NEW_IDS_PER_POLL:
                raise RuntimeError(
                    "HN poll range exceeds 5000 ids; fail closed rather than skip"
                )

            for item_id in range(prior_cursor + 1, observed_maxitem + 1):
                ids_attempted += 1
                item = client.item(item_id)
                attempt_time = _utc_now()
                if item is None:
                    self._mark_hole(item_id, observed_at_utc=attempt_time)
                    continue
                if self._insert_first_observed(
                    item,
                    observed_at_utc=attempt_time,
                ):
                    rows_inserted += 1
                self._resolve_hole(item_id, resolved_at_utc=attempt_time)

            retry_time = _utc_now()
            self._expire_old_holes(now_utc=retry_time)
            for item_id in self._pending_hole_ids(now_utc=retry_time):
                item = client.item(item_id)
                attempt_time = _utc_now()
                if item is None:
                    self._mark_hole(item_id, observed_at_utc=attempt_time)
                    continue
                if self._insert_first_observed(
                    item,
                    observed_at_utc=attempt_time,
                ):
                    rows_inserted += 1
                self._resolve_hole(item_id, resolved_at_utc=attempt_time)

            self._set_meta("cursor", str(observed_maxitem))
            self.conn.commit()
            poll_end = _utc_now()
            holes = self.hole_counts()
            unresolved = holes["pending"] + holes["expired"]
            self._record_poll(
                poll_start_utc=poll_start,
                poll_end_utc=poll_end,
                prior_cursor=prior_cursor,
                observed_maxitem=observed_maxitem,
                ids_attempted=ids_attempted,
                rows_inserted=rows_inserted,
                unresolved_holes=unresolved,
                status="ok",
            )
            return HNPollResultV3(
                prior_cursor=prior_cursor,
                observed_maxitem=observed_maxitem,
                ids_attempted=ids_attempted,
                rows_inserted=rows_inserted,
                unresolved_holes=unresolved,
                expired_holes=holes["expired"],
                poll_start_utc=poll_start,
                poll_end_utc=poll_end,
            )
        except Exception as exc:
            poll_end = _utc_now()
            holes = self.hole_counts()
            self._record_poll(
                poll_start_utc=poll_start,
                poll_end_utc=poll_end,
                prior_cursor=prior_cursor,
                observed_maxitem=observed_maxitem,
                ids_attempted=ids_attempted,
                rows_inserted=rows_inserted,
                unresolved_holes=holes["pending"] + holes["expired"],
                status="error",
                error=f"{type(exc).__name__}: {exc}",
            )
            raise

    def poll_gap_report(
        self,
        *,
        start_utc: datetime,
        end_utc: datetime,
    ) -> dict[str, object]:
        start = _as_utc(start_utc)
        end = _as_utc(end_utc)
        if start >= end:
            raise ValueError("expected shakedown start < end")
        rows = self.conn.execute(
            """
            SELECT poll_start_utc, poll_end_utc, status
            FROM polls
            WHERE poll_end_utc >= ? AND poll_start_utc <= ?
            ORDER BY poll_start_utc
            """,
            (start.isoformat(), end.isoformat()),
        ).fetchall()
        ok = [row for row in rows if str(row["status"]) == "ok"]
        gaps: list[float] = []
        cursor = start
        for row in ok:
            poll_start = _parse_iso(str(row["poll_start_utc"]))
            poll_end = _parse_iso(str(row["poll_end_utc"]))
            if poll_start > cursor:
                gaps.append((poll_start - cursor).total_seconds() / 60.0)
            if poll_end > cursor:
                cursor = poll_end
        if cursor < end:
            gaps.append((end - cursor).total_seconds() / 60.0)
        max_gap = max(gaps) if gaps else (end - start).total_seconds() / 60.0
        return {
            "start_utc": start.isoformat(),
            "end_utc": end.isoformat(),
            "successful_polls": len(ok),
            "max_gap_minutes": max_gap,
            "passes_60_minute_gate": max_gap <= 60.0,
        }
