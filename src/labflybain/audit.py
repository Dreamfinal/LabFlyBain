from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from .common import write_json_atomic


SUMMARY_SQL = """
SELECT
  COUNT(*),
  MIN(ts_utc),
  MAX(ts_utc),
  COUNT(DISTINCT ticker),
  SUM(CASE WHEN TRIM(publisher) = '' THEN 1 ELSE 0 END)
FROM articles
"""

WINDOW_SQL = """
SELECT
  COUNT(*),
  SUM(CASE WHEN SUBSTR(ts_utc, 12, 8) = '00:00:00' THEN 1 ELSE 0 END),
  SUM(CASE WHEN TRIM(publisher) = '' THEN 1 ELSE 0 END),
  COUNT(DISTINCT SUBSTR(ts_utc, 12, 8))
FROM articles
WHERE ts_utc >= ? AND ts_utc < ?
"""

YEAR_SQL = """
SELECT
  SUBSTR(ts_utc, 1, 4) AS year,
  COUNT(*) AS rows,
  SUM(CASE WHEN SUBSTR(ts_utc, 12, 8) = '00:00:00' THEN 1 ELSE 0 END),
  SUM(CASE WHEN TRIM(publisher) = '' THEN 1 ELSE 0 END),
  COUNT(DISTINCT SUBSTR(ts_utc, 12, 8))
FROM articles
WHERE ts_utc >= ? AND ts_utc < ?
GROUP BY SUBSTR(ts_utc, 1, 4)
ORDER BY year
"""


def audit_news_db(db_path: Path, config: dict[str, Any]) -> dict[str, Any]:
    split_cfg = config["splits"]
    start = split_cfg["warmup_start_utc"].replace("Z", "+00:00")
    final_end = split_cfg["holdout"][1].replace("Z", "+00:00")
    development_start = split_cfg["development"][0].replace("Z", "+00:00")

    conn = sqlite3.connect(db_path)
    try:
        columns = [row[1] for row in conn.execute("PRAGMA table_info(articles)")]
        total, min_ts, max_ts, distinct_tickers, blank_publishers = conn.execute(
            SUMMARY_SQL
        ).fetchone()
        outside = conn.execute(
            "SELECT COUNT(*) FROM articles WHERE ts_utc < ? OR ts_utc >= ?",
            (start, final_end),
        ).fetchone()[0]
        dev_start = split_cfg["development"][0].replace("Z", "+00:00")
        dev_end = split_cfg["development"][1].replace("Z", "+00:00")
        dev_ge_500 = conn.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT ticker
                FROM articles
                WHERE ts_utc >= ? AND ts_utc < ?
                GROUP BY ticker
                HAVING COUNT(*) >= 500
            )
            """,
            (dev_start, dev_end),
        ).fetchone()[0]

        split_stats: dict[str, dict[str, int]] = {}
        for name in ("development", "tuning", "holdout"):
            left, right = split_cfg[name]
            row = conn.execute(
                WINDOW_SQL,
                (left.replace("Z", "+00:00"), right.replace("Z", "+00:00")),
            ).fetchone()
            split_stats[name] = {
                "rows": int(row[0] or 0),
                "midnight_exact_rows": int(row[1] or 0),
                "blank_publisher_rows": int(row[2] or 0),
                "distinct_hhmmss_values": int(row[3] or 0),
            }

        by_year = []
        for year, rows, midnight, blank, distinct_time in conn.execute(
            YEAR_SQL, (development_start, final_end)
        ):
            by_year.append(
                {
                    "year": year,
                    "rows": int(rows),
                    "midnight_exact_rows": int(midnight or 0),
                    "blank_publisher_rows": int(blank or 0),
                    "distinct_hhmmss_values": int(distinct_time or 0),
                }
            )

        return {
            "schema_version": 1,
            "database": str(db_path),
            "columns": columns,
            "summary": {
                "rows": int(total),
                "min_ts_utc": min_ts,
                "max_ts_utc": max_ts,
                "distinct_tickers": int(distinct_tickers),
                "blank_publisher_rows": int(blank_publishers or 0),
                "rows_outside_frozen_window": int(outside),
                "development_tickers_ge_500_articles": int(dev_ge_500),
            },
            "split_time_quality": split_stats,
            "year_time_quality": by_year,
        }
    finally:
        conn.close()


def write_news_audit(
    db_path: Path, config: dict[str, Any], output_path: Path, *, repo_root: Path
) -> dict[str, Any]:
    payload = audit_news_db(db_path, config)
    try:
        payload["database"] = str(db_path.resolve().relative_to(repo_root.resolve()))
    except ValueError:
        pass
    write_json_atomic(output_path, payload)
    return payload
