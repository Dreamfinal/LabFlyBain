"""Small, serial blind-reference runner for the frozen v4 gold protocol.

The runner sends the exact Review A/B and adjudication bodies from
``GOLD_PROMPTS_V4.md``. It accepts already materialized canonical feed chunks,
reassembles complete ticks, uses the frozen page boundaries, carries only each
model stream's private state, and validates every returned story against the
raw prefix available at that page. The default invocation is
``native_inference_v4.invoke``; tests may inject an offline function.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import jsonschema

from labflybain import reference_v4 as reference
from labflybain.native_inference_v4 import (
    ArtifactPins,
    NativeInferenceConfig,
    NativeInferenceResult,
    invoke,
    sha256_bytes,
)


REVIEW_HEADING = "## Review A and independent Review B — exact instructions"
ADJUDICATION_HEADING = "## Adjudication — exact instructions"
MAX_PAGE_UTF8_BYTES = 160_000
DEFAULT_PAGE_RAW_BYTES = 80_000
MAX_GOLD_RESPONSE_UTF8_BYTES = 160_000
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_RAW_KEYS = {"record_id", "observed_at_utc", "source", "title", "url", "text"}
_CHUNK_KEYS = {"final_chunk", "observed_at_utc", "records", "tick_id"}


class GoldRunnerError(RuntimeError):
    """A safe, deterministic gold-runner failure."""


@dataclass(frozen=True)
class GoldRunnerConfig:
    native: NativeInferenceConfig
    prompts_path: Path
    review_schema_path: Path
    adjudication_schema_path: Path
    split: str
    scored_start_utc: str
    scored_end_utc: str
    page_limit_bytes: int = DEFAULT_PAGE_RAW_BYTES
    gold_response_bytes: int = MAX_GOLD_RESPONSE_UTF8_BYTES
    output_dir: Path | None = None
    holdout: bool = False
    gate_path: Path | None = None


@dataclass(frozen=True)
class GoldRunResult:
    report: dict[str, Any]
    review_a_pages: tuple[dict[str, Any], ...] | None
    review_b_pages: tuple[dict[str, Any], ...] | None
    adjudication_pages: tuple[dict[str, Any], ...] | None
    adjudication: dict[str, Any] | None


def _json_bytes(value: Any) -> bytes:
    return reference.canonical(value)


def _safe_json(raw: bytes) -> Any:
    try:
        return reference.strict_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError, json.JSONDecodeError):
        raise GoldRunnerError("json_invalid") from None


def _prompt_body(text: str, heading: str) -> str:
    marker = heading + "\n"
    start = text.find(marker)
    if start < 0:
        raise GoldRunnerError("gold_prompt_heading_missing")
    start += len(marker)
    end = text.find("\n## ", start)
    if end < 0:
        end = len(text)
    body = text[start:end].strip("\r\n") + "\n"
    if not body.strip():
        raise GoldRunnerError("gold_prompt_body_empty")
    return body


def frozen_prompt_bodies(path: Path) -> tuple[str, str, str]:
    """Return source text, exact Review A/B body, and exact adjudicator body."""
    try:
        source = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        raise GoldRunnerError("gold_prompt_unavailable") from None
    return source, _prompt_body(source, REVIEW_HEADING), _prompt_body(source, ADJUDICATION_HEADING)


def load_complete_ticks(feed_path: Path) -> list[dict[str, Any]]:
    """Read raw transport chunks and return chronological complete ticks.

    This combines only administrative transport chunks. It never changes a
    record, sorts evidence, or creates a host-derived summary.
    """
    try:
        lines = feed_path.read_bytes().splitlines()
    except OSError:
        raise GoldRunnerError("feed_unavailable") from None
    ticks: list[dict[str, Any]] = []
    current_id: str | None = None
    current_time: str | None = None
    current_records: list[dict[str, Any]] = []
    closed = False
    seen_record_ids: set[str] = set()
    for raw_line in lines:
        item = _safe_json(raw_line)
        if not isinstance(item, dict) or set(item) != _CHUNK_KEYS or not isinstance(item.get("records"), list):
            raise GoldRunnerError("feed_chunk_shape_invalid")
        tick_id, tick_time = item.get("tick_id"), item.get("observed_at_utc")
        if not isinstance(tick_id, str) or tick_id != tick_time or not isinstance(tick_time, str):
            raise GoldRunnerError("feed_tick_identity_invalid")
        try:
            reference.utc(tick_time)
        except ValueError:
            raise GoldRunnerError("feed_tick_time_invalid") from None
        if current_id != tick_id:
            if current_id is not None and not closed:
                raise GoldRunnerError("feed_tick_incomplete")
            if current_time is not None and reference.utc(tick_time) <= reference.utc(current_time):
                raise GoldRunnerError("feed_tick_order_invalid")
            current_id, current_time, current_records, closed = tick_id, tick_time, [], False
        elif closed:
            raise GoldRunnerError("feed_chunk_after_final")
        if type(item["final_chunk"]) is not bool:
            raise GoldRunnerError("feed_final_flag_invalid")
        for record in item["records"]:
            if not isinstance(record, dict) or set(record) != _RAW_KEYS:
                raise GoldRunnerError("feed_record_shape_invalid")
            if any(not isinstance(record.get(key), str) for key in _RAW_KEYS - {"text"}) or record.get("text") is not None:
                raise GoldRunnerError("feed_record_value_invalid")
            if not isinstance(record.get("record_id"), str) or not _HEX64.fullmatch(record["record_id"]):
                raise GoldRunnerError("feed_record_id_invalid")
            if record["record_id"] in seen_record_ids:
                raise GoldRunnerError("feed_duplicate_record_id")
            seen_record_ids.add(record["record_id"])
            try:
                record_time = reference.utc(record["observed_at_utc"])
            except ValueError:
                raise GoldRunnerError("feed_record_time_invalid") from None
            if record_time > reference.utc(tick_time):
                raise GoldRunnerError("feed_future_record")
            current_records.append(record)
        closed = item["final_chunk"] is True
        if closed:
            ticks.append({"final_chunk": True, "observed_at_utc": tick_time, "records": current_records, "tick_id": tick_id})
    if current_id is not None and not closed:
        raise GoldRunnerError("feed_tick_incomplete")
    return ticks


def _records(ticks: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    return [record for tick in ticks for record in tick["records"]]


def _all_ticks(pages: Sequence[Sequence[Mapping[str, Any]]]) -> list[dict[str, Any]]:
    return [copy.deepcopy(dict(tick)) for page in pages for tick in page]


def _validate_ticks(ticks: Sequence[Mapping[str, Any]]) -> None:
    previous: Any = None
    seen: set[str] = set()
    for tick in ticks:
        if not isinstance(tick, Mapping) or set(tick) != _CHUNK_KEYS or type(tick.get("final_chunk")) is not bool or tick["final_chunk"] is not True:
            raise GoldRunnerError("tick_shape_invalid")
        tick_id, tick_time = tick.get("tick_id"), tick.get("observed_at_utc")
        if not isinstance(tick_id, str) or tick_id != tick_time:
            raise GoldRunnerError("tick_identity_invalid")
        try:
            parsed = reference.utc(tick_time)
        except (TypeError, ValueError):
            raise GoldRunnerError("tick_time_invalid") from None
        if previous is not None and parsed <= previous:
            raise GoldRunnerError("tick_order_invalid")
        previous = parsed
        records = tick.get("records")
        if not isinstance(records, list):
            raise GoldRunnerError("tick_records_invalid")
        for record in records:
            if not isinstance(record, Mapping) or set(record) != _RAW_KEYS or any(not isinstance(record.get(key), str) for key in _RAW_KEYS - {"text"}) or record.get("text") is not None:
                raise GoldRunnerError("record_shape_invalid")
            record_id = record["record_id"]
            if not _HEX64.fullmatch(record_id) or record_id in seen:
                raise GoldRunnerError("record_id_invalid")
            seen.add(record_id)
            try:
                if reference.utc(record["observed_at_utc"]) > parsed:
                    raise GoldRunnerError("future_record")
            except ValueError:
                raise GoldRunnerError("record_time_invalid") from None


def _pages(ticks: list[dict[str, Any]], config: GoldRunnerConfig) -> list[list[dict[str, Any]]]:
    if type(config.page_limit_bytes) is not int or not 0 < config.page_limit_bytes <= DEFAULT_PAGE_RAW_BYTES:
        raise GoldRunnerError("page_limit_invalid")
    try:
        _validate_ticks(ticks)
        pages = reference.reference_pages(ticks, config.scored_start_utc, config.scored_end_utc, config.page_limit_bytes)
    except ValueError as exc:
        raise GoldRunnerError(str(exc)) from None
    if not pages:
        raise GoldRunnerError("no_reference_pages")
    return pages


def _prefix_records(pages: Sequence[Sequence[Mapping[str, Any]]], end: int) -> list[dict[str, Any]]:
    return _records([tick for page in pages[: end + 1] for tick in page])


def _role_config(base: NativeInferenceConfig, prompt_path: Path, schema_path: Path, response_bytes: int) -> NativeInferenceConfig:
    prompt_hash = sha256_bytes(prompt_path.read_bytes())
    schema_hash = sha256_bytes(schema_path.read_bytes())
    pins = replace(base.pins, prompt_sha256=prompt_hash, schema_sha256=schema_hash)
    return replace(base, prompt_path=prompt_path, schema_path=schema_path, pins=pins, max_response_utf8_bytes=response_bytes)


def _page_payload(config: GoldRunnerConfig, page_index: int, page_count: int, page: Sequence[Mapping[str, Any]], state: str, **extra: Any) -> dict[str, Any]:
    payload = {"scored_start_utc": config.scored_start_utc, "scored_end_utc": config.scored_end_utc,
               "page_index": page_index, "page_count": page_count, "final_page": page_index == page_count - 1,
               "previous_private_state": state or "{}", "ticks": copy.deepcopy(list(page))}
    payload.update(extra)
    return payload


def _check_payload(payload: Mapping[str, Any], native: NativeInferenceConfig, *, page: bool = False) -> None:
    raw = _json_bytes(payload)
    limit = MAX_PAGE_UTF8_BYTES if page else native.max_input_utf8_bytes
    if len(raw) > limit:
        raise GoldRunnerError("gold_page_payload_utf8_limit" if page else "gold_input_utf8_limit")


def _call(call: Callable[[Mapping[str, Any], NativeInferenceConfig], NativeInferenceResult], payload: Mapping[str, Any], native: NativeInferenceConfig) -> dict[str, Any]:
    result = call(payload, native)
    if not isinstance(result, NativeInferenceResult):
        raise GoldRunnerError("native_result_type_invalid")
    try:
        if len(result.text.encode("utf-8")) > native.max_response_utf8_bytes:
            raise GoldRunnerError("gold_response_utf8_limit")
    except (AttributeError, UnicodeEncodeError):
        raise GoldRunnerError("native_output_text_invalid") from None
    try:
        output = reference.strict_json(result.text)
    except (TypeError, ValueError, json.JSONDecodeError):
        raise GoldRunnerError("native_output_json_invalid") from None
    if not isinstance(output, dict):
        raise GoldRunnerError("native_output_object_required")
    return output


def _cited_raw_pages(pages: Sequence[Sequence[Mapping[str, Any]]], values: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    record_by_id = {record["record_id"]: record for record in _records(_all_ticks(pages))}
    cited: set[str] = set()
    for value in values:
        stories = value.get("stories") if isinstance(value, Mapping) else None
        if isinstance(value, Mapping) and "story" in value:
            stories = [value["story"]]
        if not isinstance(stories, list):
            continue
        for story in stories:
            if isinstance(story, Mapping) and isinstance(story.get("supporting_record_ids"), list):
                cited.update(item for item in story["supporting_record_ids"] if isinstance(item, str))
    if not cited <= set(record_by_id):
        raise GoldRunnerError("consolidation_support_missing")
    result: list[dict[str, Any]] = []
    for page_index, page in enumerate(pages):
        selected_ticks = []
        for tick in page:
            records = [copy.deepcopy(record) for record in tick["records"] if record["record_id"] in cited]
            if records:
                selected_ticks.append({"final_chunk": tick["final_chunk"], "observed_at_utc": tick["observed_at_utc"],
                                       "records": records, "tick_id": tick["tick_id"]})
        result.append({"page_index": page_index, "ticks": selected_ticks})
    return result


def _consolidation_payload(config: GoldRunnerConfig, pages: Sequence[Sequence[Mapping[str, Any]]], outputs: Sequence[Mapping[str, Any]], state: str, *, cited_values: Sequence[Mapping[str, Any]] = (), **extra: Any) -> dict[str, Any]:
    raw_pages = _cited_raw_pages(pages, list(outputs) + list(cited_values))
    payload: dict[str, Any] = {
        "scored_start_utc": config.scored_start_utc, "scored_end_utc": config.scored_end_utc,
        "page_index": len(pages), "page_count": len(pages), "final_page": True,
        "previous_private_state": state or "{}", "raw_pages": [
            {**page, "page_output": copy.deepcopy(outputs[page["page_index"]])}
            for page in raw_pages
        ],
    }
    payload.update(extra)
    return payload


def _proposals_from_review(review: Mapping[str, Any], label: str, pages: Sequence[Sequence[Mapping[str, Any]]]) -> list[dict[str, Any]]:
    record_page: dict[str, int] = {}
    for page_index, page in enumerate(pages):
        for record in _records(page):
            record_page[record["record_id"]] = page_index
    proposals: list[dict[str, Any]] = []
    for story_index, story in enumerate(review["stories"]):
        try:
            source_page = max(record_page[item] for item in story["supporting_record_ids"])
        except (KeyError, ValueError, TypeError):
            raise GoldRunnerError("proposal_support_page_missing") from None
        proposal_id = hashlib.sha256(f"gold-v4|{label}|{story_index}|".encode() + _json_bytes(story)).hexdigest()
        proposals.append({"proposal_id": proposal_id, "reviewer": label, "source_page_index": source_page,
                          "story": copy.deepcopy(story)})
    return proposals


def _review_pages(config: GoldRunnerConfig, pages: list[list[dict[str, Any]]], prompt: Path, call: Callable[[Mapping[str, Any], NativeInferenceConfig], NativeInferenceResult], schema: Path, label: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    outputs: list[dict[str, Any]] = []
    state = "{}"
    native = _role_config(config.native, prompt, schema, config.gold_response_bytes)
    for page_index, page in enumerate(pages):
        payload = _page_payload(config, page_index, len(pages), page, state, reviewer=label)
        _check_payload(payload, native, page=True)
        output = _call(call, payload, native)
        text = json.dumps(output, ensure_ascii=False, separators=(",", ":"))
        try:
            validated = reference.validate_reference(text, _prefix_records(pages, page_index), config.scored_start_utc, config.scored_end_utc)
        except (ValueError, jsonschema.ValidationError) as exc:
            raise GoldRunnerError(str(exc)) from None
        outputs.append(validated)
        state = validated["private_state"] or "{}"
    final_payload = _consolidation_payload(config, pages, outputs, state, cited_values=(), reviewer=label,
                                           consolidation="final_review", instruction="Return the final review JSON after processing every page.")
    _check_payload(final_payload, native, page=True)
    final_output = _call(call, final_payload, native)
    try:
        final_validated = reference.validate_reference(json.dumps(final_output, ensure_ascii=False, separators=(",", ":")),
                                                       _records(_all_ticks(pages)), config.scored_start_utc, config.scored_end_utc)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise GoldRunnerError(str(exc)) from None
    outputs.append(final_validated)
    return outputs, _proposals_from_review(final_validated, label, pages)


def _validate_adj_page(output: dict[str, Any], raw_prefix: list[dict[str, Any]], config: GoldRunnerConfig, proposal_ids: set[str]) -> None:
    try:
        jsonschema.validate(output, reference.ADJUDICATION_SCHEMA)
        if len(output["private_state"].encode("utf-8")) > 6000:
            raise ValueError("reference_state_bytes")
        reference.strict_json(output["private_state"] or "{}")
        for story in output["stories"]:
            plain = {key: value for key, value in story.items() if key != "gold_id"}
            reference.validate_reference(json.dumps({"stories": [plain], "review_notes": "", "private_state": "{}"}), raw_prefix, config.scored_start_utc, config.scored_end_utc)
        ids = [entry["proposal_id"] for entry in output["adjudication_log"]]
        if len(ids) != len(set(ids)) or set(ids) != proposal_ids:
            raise ValueError("adjudication_page_proposal_coverage")
        gold_ids = {story["gold_id"] for story in output["stories"]}
        for entry in output["adjudication_log"]:
            targets = set(entry["final_gold_ids"])
            if not targets <= gold_ids or (entry["decision"] == "reject") != (not targets):
                raise ValueError("adjudication_target_ids")
    except (ValueError, jsonschema.ValidationError) as exc:
        raise GoldRunnerError(str(exc)) from None


def _adjudicate(config: GoldRunnerConfig, pages: list[list[dict[str, Any]]], proposals: list[dict[str, Any]], prompt: Path, schema: Path, call: Callable[[Mapping[str, Any], NativeInferenceConfig], NativeInferenceResult]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    outputs: list[dict[str, Any]] = []
    state = "{}"
    native = _role_config(config.native, prompt, schema, config.gold_response_bytes)
    for page_index, page in enumerate(pages):
        available = [item for item in proposals if item["source_page_index"] <= page_index]
        payload = _page_payload(config, page_index, len(pages), page, state,
                                proposals=copy.deepcopy(available), proposal_ids_for_page=[item["proposal_id"] for item in available],
                                page_contract={"adjudication_log": "exactly all proposals supported by this raw prefix", "final_page_stories": "stories supported by this raw prefix"})
        _check_payload(payload, native, page=True)
        output = _call(call, payload, native)
        _validate_adj_page(output, _prefix_records(pages, page_index), config, {item["proposal_id"] for item in available})
        outputs.append(output)
        state = output["private_state"] or "{}"
    final_payload = _consolidation_payload(config, pages, outputs, state, cited_values=proposals,
                                           proposals=copy.deepcopy(proposals), proposal_ids_for_page=[item["proposal_id"] for item in proposals],
                                           page_contract={"adjudication_log": "exactly every A/B proposal", "final_page_stories": "full_final_story_set"},
                                           consolidation="final_adjudication", instruction="Return the final adjudication JSON after processing every page.")
    _check_payload(final_payload, native, page=True)
    final_output = _call(call, final_payload, native)
    all_records = _records(_all_ticks(pages))
    _validate_adj_page(final_output, all_records, config, {item["proposal_id"] for item in proposals})
    try:
        validated = reference.validate_reference(json.dumps(final_output, ensure_ascii=False, separators=(",", ":")), all_records,
                                                 config.scored_start_utc, config.scored_end_utc, adjudication=True, proposals=proposals)
    except (ValueError, jsonschema.ValidationError) as exc:
        raise GoldRunnerError(str(exc)) from None
    outputs.append(validated)
    return outputs, validated


def _public_gate(path: Path) -> dict[str, bool | str]:
    try:
        value = _safe_json(path.read_bytes())
    except OSError:
        raise GoldRunnerError("holdout_gate_unavailable") from None
    if not isinstance(value, dict) or not value:
        raise GoldRunnerError("holdout_gate_shape_invalid")
    safe: dict[str, bool | str] = {}
    for key, item in value.items():
        if type(item) is bool:
            safe[key] = item
        elif isinstance(item, str) and _HEX64.fullmatch(item):
            safe[key] = item
        else:
            raise GoldRunnerError("holdout_gate_exposes_non_gate_data")
    if not any(type(item) is bool for item in safe.values()):
        raise GoldRunnerError("holdout_gate_failed")
    return safe


def _write_once(path: Path, value: Any) -> str:
    if path.exists():
        raise GoldRunnerError("gold_output_exists")
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = _json_bytes(value)
    path.write_bytes(raw)
    return sha256_bytes(raw)


def run_gold(ticks: Sequence[Mapping[str, Any]], config: GoldRunnerConfig, *, invoke_fn: Callable[[Mapping[str, Any], NativeInferenceConfig], NativeInferenceResult] = invoke) -> GoldRunResult:
    """Run A/B review pages and serial adjudication without provider retries."""
    if config.native.model != "gpt-6-astra":
        raise GoldRunnerError("gold_requires_gpt_6_astra")
    if type(config.gold_response_bytes) is not int or not 0 < config.gold_response_bytes <= MAX_GOLD_RESPONSE_UTF8_BYTES:
        raise GoldRunnerError("gold_response_byte_limit_invalid")
    if config.holdout and config.gate_path is None:
        raise GoldRunnerError("holdout_gate_required")
    if config.holdout and config.output_dir is None:
        raise GoldRunnerError("holdout_output_required")
    gate = _public_gate(config.gate_path) if config.holdout and config.gate_path is not None else None
    if config.holdout and any(item is False for item in gate.values() if type(item) is bool):
        return GoldRunResult({"status": "BLOCKED_HOLDOUT_GATE", "split": config.split, "gate": gate}, None, None, None, None)
    if not isinstance(ticks, Sequence) or not ticks:
        raise GoldRunnerError("ticks_required")
    normalized = [copy.deepcopy(dict(tick)) for tick in ticks]
    pages = _pages(normalized, config)
    source_text, review_body, adjudication_body = frozen_prompt_bodies(config.prompts_path)
    review_schema = config.review_schema_path; adjudication_schema = config.adjudication_schema_path
    with tempfile.TemporaryDirectory(prefix="labflybain-gold-") as temp_dir:
        prompt_root = Path(temp_dir)
        review_path, adjudication_path = prompt_root / "review.md", prompt_root / "adjudication.md"
        review_path.write_bytes(review_body.encode("utf-8")); adjudication_path.write_bytes(adjudication_body.encode("utf-8"))
        reviews_a, proposals_a = _review_pages(config, pages, review_path, invoke_fn, review_schema, "A")
        reviews_b, proposals_b = _review_pages(config, pages, review_path, invoke_fn, review_schema, "B")
        proposals = proposals_a + proposals_b
        adjudication_pages, adjudication = _adjudicate(config, pages, proposals, adjudication_path, adjudication_schema, invoke_fn)
    hashes = {"prompts_source": sha256_bytes(source_text.encode("utf-8")), "review_prompt": sha256_bytes(review_body.encode("utf-8")), "adjudication_prompt": sha256_bytes(adjudication_body.encode("utf-8")), "review_schema": sha256_bytes(review_schema.read_bytes()), "adjudication_schema": sha256_bytes(adjudication_schema.read_bytes()), "page_layout": sha256_bytes(_json_bytes(pages))}
    if config.holdout:
        private_hashes = {"review_a": _write_once(config.output_dir / "review-a-pages.json", reviews_a), "review_b": _write_once(config.output_dir / "review-b-pages.json", reviews_b), "adjudication_pages": _write_once(config.output_dir / "adjudication-pages.json", adjudication_pages), "adjudication": _write_once(config.output_dir / "adjudication.json", adjudication)}
        report = {"status": "PASS_GOLD_HOLDOUT_PRIVATE", "split": config.split, "gate": gate, "artifact_sha256": hashes, "private_output_sha256": private_hashes}
        return GoldRunResult(report, None, None, None, None)
    report = {"status": "PASS_GOLD_REFERENCE", "split": config.split, "page_count": len(pages), "proposal_count": len(proposals), "artifact_sha256": hashes}
    if config.output_dir is not None:
        report["output_sha256"] = {"review_a": _write_once(config.output_dir / "review-a-pages.json", reviews_a), "review_b": _write_once(config.output_dir / "review-b-pages.json", reviews_b), "adjudication_pages": _write_once(config.output_dir / "adjudication-pages.json", adjudication_pages), "adjudication": _write_once(config.output_dir / "adjudication.json", adjudication)}
    return GoldRunResult(report, tuple(reviews_a), tuple(reviews_b), tuple(adjudication_pages), adjudication)
