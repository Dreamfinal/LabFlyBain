"""Capture health diagnostics without assuming a contiguous filtered sequence."""
from __future__ import annotations
from collections import Counter


def summarize_envelopes(envelopes):
    count = 0
    operations = Counter()
    previous_receive = None
    previous_provider = None
    max_receive_gap = 0
    max_provider_jump = 0
    regressions = 0
    missing_time = 0
    fields = Counter()
    for envelope in envelopes:
        count += 1
        receive = envelope["received_monotonic_ns"]
        if previous_receive is not None:
            max_receive_gap = max(max_receive_gap, receive - previous_receive)
        previous_receive = receive
        event = envelope["event"]
        provider = event.get("time_us")
        if type(provider) is int:
            if previous_provider is not None:
                max_provider_jump = max(max_provider_jump, provider - previous_provider)
                regressions += provider < previous_provider
            previous_provider = provider
        else:
            missing_time += 1
        fields["cursor_present"] += "cursor" in event
        fields["seq_present"] += "seq" in event
        commit = event.get("commit", {})
        if event.get("kind") == "commit":
            operations[commit.get("collection", "") + ":" + commit.get("operation", "")] += 1
    return {"envelopes": count, "maximum_interarrival_receive_gap_seconds": max_receive_gap / 1e9,
            "maximum_provider_time_jump_seconds": max_provider_jump / 1e6,
            "provider_time_regressions_in_receive_order": regressions,
            "missing_integer_provider_time": missing_time, "provider_field_presence": dict(fields),
            "operations_including_replay_duplicates": dict(operations),
            "global_upstream_coverage": "UNKNOWN",
            "gap_interpretation": "jumps/silence are anomaly indicators, not a proof of missing filtered events"}
