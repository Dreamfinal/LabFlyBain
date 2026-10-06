"""Observed same-source comparator, never a certificate of upstream completeness."""
from __future__ import annotations
import hashlib
import json


def event_digest(event: dict) -> str:
    return hashlib.sha256(json.dumps(event, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode("utf-8")).hexdigest()


def compare_streams(primary, shadow, edge_margin_us: int = 3_000_000, *, clock_domain: str = "legacy_provider_time_us", edge_margin_cursor: int = 1):
    """Compare unique commits inside common explicit clock bounds.

    Both inputs must be plain decoded event iterables. A filtered cursor/sequence
    is not assumed contiguous. Missing sets expose only differential observed
    loss; correlated upstream loss remains unknown. Repaired captures use the
    provider cursor for range alignment; legacy D095 captures explicitly use
    provider ``time_us``.
    """
    if clock_domain not in {"provider_cursor", "legacy_provider_time_us"}:
        raise ValueError("continuity comparison requires provider_cursor or legacy_provider_time_us")
    def collect(events):
        rows = {}
        seen_clocks = []
        for event in events:
            clock = event.get("cursor") if clock_domain == "provider_cursor" else event.get("time_us")
            commit = event.get("commit", {})
            if (type(clock) is int and event.get("kind") == "commit"
                    and commit.get("collection") in
                    {"app.bsky.feed.post", "app.bsky.feed.repost"}):
                seen_clocks.append(clock)
                rows[event_digest(event)] = clock
        return rows, seen_clocks
    a, ta = collect(primary)
    b, tb = collect(shadow)
    if not ta or not tb:
        return {"status": "INSUFFICIENT_DATA", "upstream_completeness": "UNKNOWN"}
    edge_margin = edge_margin_cursor if clock_domain == "provider_cursor" else edge_margin_us
    lower = max(min(ta), min(tb)) + edge_margin
    upper = min(max(ta), max(tb)) - edge_margin
    if upper <= lower:
        return {"status": "INSUFFICIENT_OVERLAP", "upstream_completeness": "UNKNOWN"}
    aa = {h for h, t in a.items() if lower <= t <= upper}
    bb = {h for h, t in b.items() if lower <= t <= upper}
    missing = bb - aa
    extra = aa - bb
    def set_pin(values):
        return hashlib.sha256("\n".join(sorted(values)).encode("ascii")).hexdigest()
    result = {"status": "COMPARED", "clock_domain": clock_domain,
            "primary_unique_commits": len(aa), "shadow_unique_commits": len(bb),
            "intersection": len(aa & bb), "missing_from_primary": len(missing),
            "missing_from_shadow": len(extra), "missing_from_primary_set_sha256": set_pin(missing),
            "missing_from_shadow_set_sha256": set_pin(extra),
            "primary_capture_relative_to_shadow": len(aa & bb) / len(bb) if bb else None,
            "upstream_completeness": "UNKNOWN",
            "claim_boundary": "two local same-source subscriptions; common-mode provider loss unmeasured"}
    if clock_domain == "provider_cursor":
        result.update({"common_lower_cursor": lower, "common_upper_cursor": upper,
                       "common_cursor_span": upper - lower})
    else:
        result.update({"common_lower_time_us": lower, "common_upper_time_us": upper,
                       "common_seconds": (upper - lower) / 1e6})
    return result
