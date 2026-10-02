"""Strict blind-reference mechanics; contains no contestant intelligence."""
from __future__ import annotations

import copy
import hashlib
import json
from datetime import datetime

import jsonschema


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False)+"\n").encode("utf-8")


def utc(value):
    parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    if parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
        raise ValueError("noncanonical_datetime")
    return parsed


def strict_json(text):
    def pairs(items):
        output = {}
        for key, value in items:
            if key in output:
                raise ValueError("duplicate_json_key")
            output[key] = value
        return output
    def invalid(_):
        raise ValueError("nonfinite_json")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def object_schema(properties):
    return {"type": "object", "additionalProperties": False,
            "required": list(properties), "properties": properties}


TEXT = {"type": "string", "minLength": 1}
ID = {"type": "string", "pattern": "^[a-f0-9]{64}$"}
STAMP = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
STORY = object_schema({
    "description": TEXT, "entities": {"type": "array", "minItems": 1, "items": TEXT},
    "relation": TEXT, "earliest_observable_utc": {
        **STAMP, "description": "The cited raw-record observation time when its prefix first supports this development, strictly after scored_start_utc and no later than scored_end_utc."},
    "supporting_record_ids": {"type": "array", "minItems": 1, "items": ID},
    "last_support_utc": {
        **STAMP, "description": "Exactly the maximum observed_at_utc among this story's supporting_record_ids; cite only supplied raw IDs."},
    "importance": {"type": "string", "enum": ["INVESTIGATE", "WRITE"]},
    "evidence_rationale": TEXT})
REVIEW_SCHEMA = object_schema({
    "stories": {"type": "array", "items": STORY},
    "review_notes": {"type": "string"}, "private_state": {
        "type": "string", "maxLength": 6000,
        "description": "A valid serialized JSON value for your own continuation state, at most 6000 UTF-8 bytes. Use '{}' when empty."}})
GOLD_STORY = copy.deepcopy(STORY)
GOLD_STORY["properties"]["gold_id"] = TEXT
GOLD_STORY["required"].append("gold_id")
LOG_ITEM = object_schema({
    "proposal_id": TEXT, "decision": {"type": "string", "enum": ["accept", "merge", "split", "reject"]},
    "final_gold_ids": {"type": "array", "items": TEXT}, "reason": TEXT})
ADJUDICATION_SCHEMA = object_schema({
    "stories": {"type": "array", "items": GOLD_STORY},
    "adjudication_log": {"type": "array", "items": LOG_ITEM},
    "review_notes": {"type": "string"}, "private_state": {
        "type": "string", "maxLength": 6000,
        "description": "A valid serialized JSON value for your own continuation state, at most 6000 UTF-8 bytes. Use '{}' when empty."}})
MATCH_SCHEMA = object_schema({
    "pairs": {"type": "array", "items": object_schema({
        "candidate_pair_id": TEXT, "R": {"type": "number", "enum": [0, .25, .5, .75, 1]},
        "alias_map": {"type": "array", "items": object_schema({
            "from": TEXT, "to": TEXT,
            "supporting_record_ids": {"type": "array", "minItems": 1, "items": ID}})},
        "rationale": TEXT,
        "supporting_record_ids": {"type": "array", "minItems": 1, "items": ID}})}})


def validate_reference(text, records, scored_start, scored_end, *, adjudication=False, proposals=None):
    output = strict_json(text)
    jsonschema.validate(output, ADJUDICATION_SCHEMA if adjudication else REVIEW_SCHEMA)
    if len(output["private_state"].encode("utf-8")) > 6000:
        raise ValueError("reference_state_bytes")
    strict_json(output["private_state"] or "{}")
    start, end = utc(scored_start), utc(scored_end)
    observed = {r["record_id"]: utc(r["observed_at_utc"]) for r in records}
    if any(timestamp > end for timestamp in observed.values()):
        raise ValueError("reference_future_raw_record")
    for story in output["stories"]:
        support = story["supporting_record_ids"]
        if len(support) != len(set(support)) or not set(support) <= observed.keys():
            raise ValueError("reference_support_ids")
        earliest, latest = utc(story["earliest_observable_utc"]), utc(story["last_support_utc"])
        times = [observed[ident] for ident in support]
        if not start < earliest <= latest <= end or latest != max(times) or earliest not in times:
            raise ValueError("reference_supported_interval")
    if adjudication:
        ids = [s["gold_id"] for s in output["stories"]]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate_gold_id")
        proposals = proposals or []
        expected = {p["proposal_id"] for p in proposals}
        log = output["adjudication_log"]
        if len(log) != len(expected) or {p["proposal_id"] for p in log} != expected:
            raise ValueError("adjudication_proposal_coverage")
        covered = set()
        for entry in log:
            targets = set(entry["final_gold_ids"])
            if not targets <= set(ids) or (entry["decision"] == "reject") != (not targets):
                raise ValueError("adjudication_target_ids")
            covered |= targets
        if covered != set(ids):
            raise ValueError("uncited_adjudicated_story")
    return output


def validate_match(text, pairs):
    """Validate every blinded pair against its own permitted evidence prefix."""
    output = strict_json(text)
    jsonschema.validate(output, MATCH_SCHEMA)
    expected = {pair["candidate_pair_id"]: pair for pair in pairs}
    if len(expected) != len(pairs):
        raise ValueError("duplicate_input_pair_id")
    results = output["pairs"]
    identifiers = [entry["candidate_pair_id"] for entry in results]
    if len(identifiers) != len(set(identifiers)) or set(identifiers) != set(expected):
        raise ValueError("match_pair_coverage")
    for entry in results:
        pair = expected[entry["candidate_pair_id"]]
        prediction_time = utc(pair["prediction_at_utc"])
        observed = {r["record_id"]: utc(r["observed_at_utc"]) for r in pair["raw_records"]}
        if any(t > prediction_time for t in observed.values()):
            raise ValueError("match_future_raw_record")
        for support in [entry["supporting_record_ids"]]+[a["supporting_record_ids"] for a in entry["alias_map"]]:
            if len(support) != len(set(support)) or not set(support) <= observed.keys():
                raise ValueError("match_support_ids")
        aliases = {}
        for alias in entry["alias_map"]:
            origin = alias["from"].strip().casefold()
            target = alias["to"].strip().casefold()
            if not origin or not target or (origin in aliases and aliases[origin] != target):
                raise ValueError("conflicting_whole_concept_alias")
            aliases[origin] = target
    return output


def numbered_proposals(review, label):
    return [{"proposal_id": hashlib.sha256(label.encode()+b"|"+str(i).encode()+b"|"+canonical(s)).hexdigest(),
             "story": s} for i, s in enumerate(review["stories"])]


def reference_pages(ticks, scored_start, scored_end, limit=160000):
    """Same chronological boundaries for A/B/adjudicator, with state space reserved."""
    metadata = {"scored_start_utc": scored_start, "scored_end_utc": scored_end,
                "previous_private_state": '"'*6000, "final_page": False, "ticks": []}
    pages, page = [], []
    for tick in ticks:
        candidate = {**metadata, "ticks": page+[tick]}
        if len(canonical(candidate)) > limit:
            if page:
                pages.append(page)
                page = []
            if len(canonical({**metadata, "ticks": [tick]})) > limit:
                raise ValueError("reference_oversized_tick_requires_transport_chunks")
        page.append(tick)
    if page:
        pages.append(page)
    return pages
