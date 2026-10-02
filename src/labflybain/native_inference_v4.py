"""Caller-pinned direct native app-server transport.

Use ``invoke(payload, NativeInferenceConfig(...))`` for one fresh native turn.
The caller supplies model-specific artifacts and their SHA-256 pins. Reports
contain hashes, safe codes, timing, usage, and effective configuration only.
There is no provider override, proxy, credential copy, fallback, retry, or
data discovery in this module.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import queue
import re
import subprocess
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping

import jsonschema

SUPPORTED_MODELS = frozenset({"gpt-6-luna", "gpt-6-astra"})
EFFECTIVE_EFFORT = "high"
WATCHDOG_SECONDS = 900.0
MAX_RESPONSE_UTF8_BYTES = 32_000
MAX_CONFIGURABLE_RESPONSE_UTF8_BYTES = 160_000
MAX_PRIVATE_STATE_UTF8_BYTES = 6_000
DEFAULT_MAX_INPUT_UTF8_BYTES = 2_000_000
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_PROXY_ENV = {"http_proxy", "https_proxy", "all_proxy", "no_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"}
_BASE_ENV = {"OPENAI_BASE_URL", "OPENAI_API_BASE", "CHATGPT_BASE_URL", "CODEX_BASE_URL"}
_TRANSPORT_KEYS = {"model_provider", "provider", "base_url", "api_base", "endpoint", "openai_base_url", "chatgpt_base_url", "codex_base_url"}
_SAFE_CODES = {"native_stdin_missing", "native_send_partial", "native_send_unknown_partial", "unexpected_rpc_id", "native_rpc_result_invalid", "native_effective_config", "native_thread_missing", "native_turn_missing", "native_turn_incomplete", "missing_output", "usage_missing_total", "provider_identity_conflict", "response_utf8_limit", "response_schema_invalid", "private_state_invalid", "duplicate_json_key", "nonfinite_json", "native_event_invalid"}


class NativeInferenceError(RuntimeError):
    """A safe, classified failure from one invocation."""

    def __init__(self, code: str, report: dict[str, Any]) -> None:
        super().__init__(code)
        self.code, self.report = code, report


@dataclass(frozen=True)
class ArtifactPins:
    native_binary_sha256: str
    catalog_sha256: str
    prompt_sha256: str
    schema_sha256: str
    rpc_template_sha256: str


@dataclass(frozen=True)
class NativeInferenceConfig:
    model: str
    native_binary: Path
    profile_dir: Path
    catalog_path: Path
    prompt_path: Path
    schema_path: Path
    rpc_template_path: Path
    empty_cwd: Path
    pins: ArtifactPins
    watchdog_seconds: float = WATCHDOG_SECONDS
    max_input_utf8_bytes: int = DEFAULT_MAX_INPUT_UTF8_BYTES
    max_response_utf8_bytes: int = MAX_RESPONSE_UTF8_BYTES


@dataclass(frozen=True)
class NativeInferenceResult:
    text: str
    usage: dict[str, int | None]
    timing: dict[str, int]
    config: dict[str, Any]
    input_sha256: str
    output_sha256: str
    turn_start_sent: bool
    turn_started: bool
    attempted_model_call: bool
    report: dict[str, Any]

    def to_report(self) -> dict[str, Any]:
        return copy.deepcopy(self.report)


@dataclass
class _Run:
    started_ns: int
    stage: str = "preflight"
    turn_attempted: bool = False
    turn_sent: bool = False
    turn_send_state: str = "not_attempted"
    turn_started: bool = False
    thread_id: str | None = None
    turn_id: str | None = None
    local_startup_cause: str | None = None
    events: list[dict[str, Any]] = field(default_factory=list)
    stderr: list[str] = field(default_factory=list)
    stderr_lock: threading.Lock = field(default_factory=threading.Lock)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _safe_code(value: str, fallback: str) -> str:
    return value if value in _SAFE_CODES else fallback


def _strict(value: str | bytes) -> Any:
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, item in items:
            if key in result:
                raise ValueError("duplicate_json_key")
            result[key] = item
        return result

    def nonfinite(_value: str) -> None:
        raise ValueError("nonfinite_json")

    return json.loads(value, object_pairs_hook=pairs, parse_constant=nonfinite)


def _preflight(code: str) -> NativeInferenceError:
    return NativeInferenceError(code, {"status": "FAILED_NATIVE_INFERENCE", "stage": "preflight", "failure_code": code,
        "turn_start_attempted": False, "turn_start_sent": False, "turn_start_send_state": "not_attempted",
        "turn_started": False, "attempted_model_call": False, "local_startup_cause": None, "raw_error_persisted": False})


def _fail(run: _Run, code: str) -> NativeInferenceError:
    end = time.perf_counter_ns()
    return NativeInferenceError(code, {"status": "FAILED_NATIVE_INFERENCE", "stage": run.stage, "failure_code": code,
        "turn_start_attempted": run.turn_attempted, "turn_start_sent": run.turn_sent,
        "turn_start_send_state": run.turn_send_state, "turn_started": run.turn_started,
        "attempted_model_call": run.turn_attempted, "local_startup_cause": run.local_startup_cause,
        "timing": {"started_perf_counter_ns": run.started_ns, "finished_perf_counter_ns": end,
                   "elapsed_perf_counter_ns": max(0, end - run.started_ns)}, "raw_error_persisted": False})


def _read_json(path: Path) -> tuple[Any, bytes]:
    raw = path.read_bytes()
    return _strict(raw.decode("utf-8")), raw


def _template(raw: bytes) -> dict[str, Any]:
    try:
        records = [_strict(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    except (UnicodeDecodeError, TypeError, ValueError, json.JSONDecodeError):
        raise _preflight("rpc_template_invalid") from None
    if not all(isinstance(item, dict) for item in records):
        raise _preflight("rpc_template_invalid")
    methods: dict[str, list[dict[str, Any]]] = {}
    for item in records:
        if isinstance(item.get("method"), str):
            methods.setdefault(item["method"], []).append(item)
    required = ("initialize", "initialized", "thread/start", "turn/start")
    if any(len(methods.get(name, [])) != 1 for name in required):
        raise _preflight("rpc_template_methods_missing")
    initialize, initialized = methods["initialize"][0], methods["initialized"][0]
    thread, turn = copy.deepcopy(methods["thread/start"][0]), copy.deepcopy(methods["turn/start"][0])
    if initialize.get("id") != 1 or thread.get("id") != 2 or turn.get("id") != 3:
        raise _preflight("rpc_template_ids_invalid")
    tp, up = thread.get("params"), turn.get("params")
    if not isinstance(tp, dict) or not isinstance(up, dict) or not isinstance(tp.get("config"), dict):
        raise _preflight("rpc_template_params_invalid")
    policies = {"allowProviderModelFallback": False, "sandbox": "read-only", "ephemeral": True,
                "approvalPolicy": "never", "environments": [], "dynamicTools": [], "selectedCapabilityRoots": []}
    if any(tp.get(key) != value for key, value in policies.items()):
        raise _preflight("rpc_template_thread_policy_invalid")
    config = tp["config"]
    if any(key in config for key in _TRANSPORT_KEYS):
        raise _preflight("rpc_template_transport_override")
    features = config.get("features")
    if not isinstance(features, dict) or any(type(value) is not bool for value in features.values()):
        raise _preflight("rpc_template_features_invalid")
    if features.get("skip_host_skill_discovery") is not True or any(value is not False for key, value in features.items() if key != "skip_host_skill_discovery"):
        raise _preflight("rpc_template_features_not_off")
    inherited = ("include_permissions_instructions", "include_apps_instructions", "include_environment_context", "include_collaboration_mode_instructions")
    if any(config.get(key) is not False for key in inherited) or config.get("project_doc_max_bytes") != 0 or config.get("project_root_markers") != []:
        raise _preflight("rpc_template_instruction_or_project_discovery_enabled")
    required_turn = ("input", "model", "effort", "outputSchema", "cwd", "environments", "runtimeWorkspaceRoots", "sandboxPolicy")
    if any(key not in up for key in required_turn) or up.get("sandboxPolicy") != {"type": "readOnly", "networkAccess": False}:
        raise _preflight("rpc_template_turn_policy_invalid")
    return {"initialize": copy.deepcopy(initialize), "initialized": copy.deepcopy(initialized), "thread": thread, "turn": turn, "features": features}


def _validate_config(config: NativeInferenceConfig) -> tuple[dict[str, Any], str, dict[str, Any]]:
    if type(config.model) is not str or config.model not in SUPPORTED_MODELS:
        raise _preflight("unsupported_model")
    paths = (config.native_binary, config.profile_dir, config.catalog_path, config.prompt_path, config.schema_path, config.rpc_template_path, config.empty_cwd)
    if any(not isinstance(path, Path) for path in paths):
        raise _preflight("path_invalid")
    if not config.native_binary.is_file():
        raise _preflight("native_binary_missing")
    if type(config.watchdog_seconds) not in (int, float) or isinstance(config.watchdog_seconds, bool) or not math.isfinite(config.watchdog_seconds) or not 0 < config.watchdog_seconds <= WATCHDOG_SECONDS:
        raise _preflight("invalid_watchdog")
    if type(config.max_input_utf8_bytes) is not int or config.max_input_utf8_bytes <= 0:
        raise _preflight("invalid_input_byte_limit")
    if type(config.max_response_utf8_bytes) is not int or not 0 < config.max_response_utf8_bytes <= MAX_CONFIGURABLE_RESPONSE_UTF8_BYTES:
        raise _preflight("invalid_response_byte_limit")
    try:
        binary = config.native_binary.read_bytes()
        catalog, catalog_raw = _read_json(config.catalog_path)
        prompt_raw = config.prompt_path.read_bytes(); prompt = prompt_raw.decode("utf-8")
        schema, schema_raw = _read_json(config.schema_path); rpc_raw = config.rpc_template_path.read_bytes()
    except FileNotFoundError:
        raise _preflight("artifact_missing") from None
    except UnicodeDecodeError:
        raise _preflight("artifact_not_utf8") from None
    except (OSError, TypeError, ValueError, json.JSONDecodeError):
        raise _preflight("artifact_unavailable_or_invalid") from None
    pins = (config.pins.native_binary_sha256, config.pins.catalog_sha256, config.pins.prompt_sha256,
            config.pins.schema_sha256, config.pins.rpc_template_sha256)
    if any(type(pin) is not str or _HEX64.fullmatch(pin) is None for pin in pins):
        raise _preflight("artifact_hash_pin_invalid")
    actual = (sha256_bytes(binary), sha256_bytes(catalog_raw), sha256_bytes(prompt_raw), sha256_bytes(schema_raw), sha256_bytes(rpc_raw))
    if actual != pins:
        raise _preflight("artifact_hash_mismatch")
    models = catalog.get("models") if isinstance(catalog, dict) else None
    matches = [item for item in (models or []) if isinstance(item, dict) and item.get("slug") == config.model]
    if len(matches) != 1:
        raise _preflight("catalog_model_missing_or_ambiguous")
    levels = matches[0].get("supported_reasoning_levels")
    if not isinstance(levels, list) or not any(isinstance(item, dict) and item.get("effort") == EFFECTIVE_EFFORT for item in levels):
        raise _preflight("catalog_high_unsupported")
    if not isinstance(schema, dict):
        raise _preflight("schema_shape_invalid")
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
    except jsonschema.exceptions.SchemaError:
        raise _preflight("schema_invalid") from None
    return schema, prompt, _template(rpc_raw)


def _input(payload: Mapping[str, Any], maximum: int) -> tuple[str, bytes]:
    if not isinstance(payload, Mapping):
        raise _preflight("input_payload_not_object")
    try:
        text = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
        raw = text.encode("utf-8")
    except (TypeError, ValueError, UnicodeEncodeError):
        raise _preflight("input_payload_invalid") from None
    if len(raw) > maximum:
        raise _preflight("input_payload_utf8_limit")
    return text, raw


def _env(config: NativeInferenceConfig) -> dict[str, str]:
    allowed = {"PATH", "SystemRoot", "WINDIR", "TEMP", "TMP", "LOCALAPPDATA", "PROGRAMDATA"}
    result = {key: value for key, value in os.environ.items() if key in allowed}
    result.update({"CODEX_HOME": str(config.profile_dir), "HOME": str(config.profile_dir.parent / "native-home"),
                   "USERPROFILE": str(config.profile_dir.parent / "native-home"), "NO_COLOR": "1"})
    return {key: value for key, value in result.items() if key not in _PROXY_ENV and key not in _BASE_ENV}


def _args(config: NativeInferenceConfig, features: Mapping[str, bool]) -> list[str]:
    args = [str(config.native_binary), "app-server", "--stdio"]
    for name in sorted(features):
        args += ["--enable" if features[name] else "--disable", name]
    args += ["-c", 'approval_policy="never"', "-c", 'web_search="disabled"', "-c", f'model="{config.model}"',
             "-c", 'model_reasoning_effort="high"', "-c", "project_doc_max_bytes=0", "-c", "project_root_markers=[]",
             "-c", f'model_catalog_json="{config.catalog_path.resolve()}"', "-c", "tools.update_plan={enabled=false}",
             "-c", "tools.experimental_request_user_input={enabled=false}"]
    return args


def _stderr_add(run: _Run, line: str) -> None:
    with run.stderr_lock:
        if sum(map(len, run.stderr)) < 16_384:
            run.stderr.append(line[:2_048])


def _startup_cause(detail: str) -> str | None:
    if not detail:
        return None
    if re.search(r"reserved|cannot override|cannot be overridden|built.?in", detail, re.I) and re.search(r"openai|provider", detail, re.I):
        return "reserved_provider_override"
    if re.search(r"permission|access denied|eacces", detail, re.I):
        return "native_startup_permission_failure"
    if re.search(r"auth|credential|token|login", detail, re.I):
        return "native_startup_auth_failure"
    if re.search(r"config|catalog|profile|setting|invalid argument", detail, re.I):
        return "native_startup_configuration_failure"
    return "native_startup_error"


class _Reader:
    def __init__(self, process: Any, run: _Run) -> None:
        self.process, self.run, self.events = process, run, queue.Queue()
        threading.Thread(target=self._stdout, daemon=True).start(); self.err_thread = threading.Thread(target=self._stderr, daemon=True); self.err_thread.start()

    def _stdout(self) -> None:
        try:
            if self.process.stdout is None:
                self.events.put({"__local": "native_stdout_missing"}); return
            for line in self.process.stdout:
                try:
                    item = _strict(line); self.events.put(item if isinstance(item, dict) else {"__local": "native_stdout_non_object"})
                except (TypeError, ValueError, json.JSONDecodeError):
                    self.events.put({"__local": "native_stdout_invalid_json"})
        finally:
            self.events.put({"__local": "native_stdout_closed"})

    def _stderr(self) -> None:
        if self.process.stderr is not None:
            for line in self.process.stderr: _stderr_add(self.run, line)

    def detail(self) -> str:
        self.err_thread.join(timeout=0.1)
        with self.run.stderr_lock: return "\n".join(self.run.stderr)

    def drain(self) -> list[dict[str, Any]]:
        result = []
        while True:
            try: result.append(self.events.get_nowait())
            except queue.Empty: return result


def _send(process: Any, message: dict[str, Any]) -> None:
    if process.stdin is None: raise RuntimeError("native_stdin_missing")
    line = json.dumps(message, ensure_ascii=False, separators=(",", ":")) + "\n"
    try:
        written = process.stdin.write(line)
    except Exception: raise RuntimeError("native_send_unknown_partial") from None
    if isinstance(written, int) and written != len(line): raise RuntimeError("native_send_partial")
    try:
        process.stdin.flush()
    except Exception: raise RuntimeError("native_send_unknown_partial") from None


def _wait(reader: _Reader, run: _Run, deadline: float, predicate: Callable[[dict[str, Any]], bool]) -> dict[str, Any]:
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0: raise _fail(run, "watchdog_timeout")
        try: event = reader.events.get(timeout=remaining)
        except queue.Empty: raise _fail(run, "watchdog_timeout") from None
        local = event.get("__local")
        if isinstance(local, str):
            cause = _startup_cause(reader.detail()) if not run.turn_attempted else None
            if cause: run.local_startup_cause = cause
            raise _fail(run, "reserved_provider_override" if cause == "reserved_provider_override" else local)
        if not isinstance(event, dict): raise _fail(run, "native_event_invalid")
        run.events.append(event)
        if event.get("id") is not None and "error" in event:
            cause = _startup_cause(json.dumps(event, ensure_ascii=False, separators=(",", ":"))) if not run.turn_attempted else None
            if cause: run.local_startup_cause = cause
            raise _fail(run, "reserved_provider_override" if cause == "reserved_provider_override" else "native_rpc_error")
        if predicate(event): return event


def _rpc(event: dict[str, Any], request_id: int) -> dict[str, Any]:
    if event.get("id") != request_id: raise ValueError("unexpected_rpc_id")
    if "error" in event or not isinstance(event.get("result"), dict): raise ValueError("native_rpc_result_invalid")
    return event["result"]


def _validate_output(text: str, schema: dict[str, Any], maximum: int) -> None:
    if len(text.encode("utf-8")) > maximum: raise ValueError("response_utf8_limit")
    value = _strict(text)
    if list(jsonschema.Draft202012Validator(schema).iter_errors(value)): raise ValueError("response_schema_invalid")
    if isinstance(value, dict) and "private_state" in value:
        state = value["private_state"]
        if not isinstance(state, str) or len(state.encode("utf-8")) > MAX_PRIVATE_STATE_UTF8_BYTES: raise ValueError("private_state_invalid")
        _strict(state)


def _text(events: list[dict[str, Any]], turn_id: str) -> str:
    messages = [event["params"]["item"]["text"] for event in events if event.get("method") == "item/completed" and isinstance(event.get("params"), dict) and event["params"].get("turnId") == turn_id and isinstance(event["params"].get("item"), dict) and event["params"]["item"].get("type") == "agentMessage" and isinstance(event["params"]["item"].get("text"), str)]
    if messages: return messages[-1]
    for event in reversed(events):
        params = event.get("params")
        turn = params.get("turn") if isinstance(params, dict) else None
        if event.get("method") == "turn/completed" and isinstance(turn, dict) and isinstance(turn.get("items"), list):
            for item in reversed(turn["items"]):
                if isinstance(item, dict) and item.get("type") == "agentMessage" and isinstance(item.get("text"), str): return item["text"]
    raise ValueError("missing_output")


def _usage(events: list[dict[str, Any]], thread_id: str, turn_id: str) -> dict[str, int | None]:
    candidates: list[Any] = []
    for event in events:
        params = event.get("params")
        if not isinstance(params, dict): continue
        if event.get("method") == "rawResponse/completed" and params.get("turnId") == turn_id: candidates.append(params.get("usage"))
        elif event.get("method") == "thread/tokenUsage/updated" and params.get("threadId") == thread_id and isinstance(params.get("tokenUsage"), dict): candidates.append(params["tokenUsage"].get("last"))
    candidate = next((item for item in candidates if isinstance(item, dict) and all(type(item.get(key)) is int and item[key] >= 0 for key in ("inputTokens", "outputTokens"))), None)
    if candidate is None: raise ValueError("usage_missing_total")
    return {key: candidate.get(key) if type(candidate.get(key)) is int and candidate[key] >= 0 else None for key in ("inputTokens", "outputTokens", "cachedInputTokens", "reasoningOutputTokens", "totalTokens")}


def _identity(events: list[dict[str, Any]], model: str) -> tuple[str | None, str | None]:
    models, efforts = [], []
    for event in events:
        if event.get("method") != "rawResponse/completed" or not isinstance(event.get("params"), dict): continue
        for key, values in (("model", models), ("effort", efforts)):
            value = event["params"].get(key)
            if value is not None:
                if type(value) is not str: raise ValueError("provider_identity_conflict")
                values.append(value)
    if len(set(models)) > 1 or len(set(efforts)) > 1: raise ValueError("provider_identity_conflict")
    remote_model, remote_effort = (models[0] if models else None), (efforts[0] if efforts else None)
    if remote_model not in (None, model) or remote_effort not in (None, EFFECTIVE_EFFORT): raise ValueError("provider_identity_conflict")
    return remote_model, remote_effort


def _prepare_cwd(path: Path) -> None:
    try:
        path.mkdir(parents=True, exist_ok=True)
        if any(path.iterdir()): raise _preflight("cwd_not_empty")
    except OSError: raise _preflight("cwd_unavailable") from None


def _shutdown(process: Any) -> None:
    try: process.terminate(); process.wait(timeout=5)
    except Exception:
        try: process.kill(); process.wait(timeout=5)
        except Exception: pass


def invoke(input_payload: Mapping[str, Any], config: NativeInferenceConfig, *, popen_factory: Callable[..., Any] | None = None) -> NativeInferenceResult:
    """Start exactly one fresh native turn and return validated text/usage."""
    schema, prompt, template = _validate_config(config); input_text, input_raw = _input(input_payload, config.max_input_utf8_bytes); _prepare_cwd(config.empty_cwd)
    try:
        config.profile_dir.mkdir(parents=True, exist_ok=True); (config.profile_dir.parent / "native-home").mkdir(parents=True, exist_ok=True)
    except OSError: raise _preflight("profile_unavailable") from None
    run, process, reader = _Run(time.perf_counter_ns()), None, None
    try:
        run.stage = "process_start"
        process = (popen_factory or subprocess.Popen)(_args(config, template["features"]), cwd=str(config.empty_cwd), env=_env(config), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="strict", bufsize=1)
        reader = _Reader(process, run); deadline = time.monotonic() + config.watchdog_seconds
        run.stage = "initialize"
        _send(process, copy.deepcopy(template["initialize"]))
        _rpc(_wait(reader, run, deadline, lambda event: event.get("id") == 1), 1)
        _send(process, copy.deepcopy(template["initialized"]))
        run.stage = "thread_start"; thread_request = copy.deepcopy(template["thread"]); tp = thread_request["params"]
        tp.update({"model": config.model, "modelProvider": "openai", "cwd": str(config.empty_cwd), "baseInstructions": prompt, "runtimeWorkspaceRoots": [str(config.empty_cwd)]})
        tp["config"].update({"model": config.model, "model_reasoning_effort": EFFECTIVE_EFFORT, "model_catalog_json": str(config.catalog_path.resolve())})
        _send(process, thread_request)
        thread_result = _rpc(_wait(reader, run, deadline, lambda event: event.get("id") == 2), 2)
        if thread_result.get("model") != config.model or thread_result.get("reasoningEffort") != EFFECTIVE_EFFORT or thread_result.get("instructionSources") != []: raise ValueError("native_effective_config")
        thread = thread_result.get("thread")
        if not isinstance(thread, dict) or not isinstance(thread.get("id"), str) or not thread["id"]: raise ValueError("native_thread_missing")
        run.thread_id = thread["id"]
        run.stage = "turn_start"; turn_request = copy.deepcopy(template["turn"]); up = turn_request["params"]
        up.update({"threadId": run.thread_id, "input": [{"type": "text", "text": input_text}], "model": config.model, "effort": EFFECTIVE_EFFORT, "outputSchema": copy.deepcopy(schema), "cwd": str(config.empty_cwd), "runtimeWorkspaceRoots": [str(config.empty_cwd)]})
        run.turn_attempted, run.turn_send_state = True, "attempted"
        try: _send(process, turn_request)
        except RuntimeError as exc:
            code = _safe_code(str(exc), "native_send_failed"); run.turn_send_state = {"native_stdin_missing": "failed_before_body", "native_send_partial": "partial"}.get(code, "unknown_partial"); raise _fail(run, code) from None
        run.turn_sent, run.turn_send_state = True, "sent"; turn_result = _rpc(_wait(reader, run, deadline, lambda event: event.get("id") == 3), 3); turn = turn_result.get("turn")
        if not isinstance(turn, dict) or not isinstance(turn.get("id"), str) or not turn["id"]: raise ValueError("native_turn_missing")
        run.turn_id, run.turn_started, run.stage = turn["id"], True, "turn_running"
        done = _wait(reader, run, deadline, lambda event: event.get("method") == "turn/completed" and isinstance(event.get("params"), dict) and isinstance(event["params"].get("turn"), dict) and event["params"]["turn"].get("id") == run.turn_id)
        if done["params"]["turn"].get("status") != "completed": raise ValueError("native_turn_incomplete")
        run.events.extend(reader.drain()); text = _text(run.events, run.turn_id); _validate_output(text, schema, config.max_response_utf8_bytes); usage = _usage(run.events, run.thread_id, run.turn_id); provider_model, provider_effort = _identity(run.events, config.model)
        safe_config = {"requested_model": config.model, "requested_effort": EFFECTIVE_EFFORT, "effective_model": thread_result["model"], "effective_effort": thread_result["reasoningEffort"], "instruction_sources": [], "provider_model": provider_model, "provider_effort": provider_effort, "provider_identity_unknown": provider_model is None or provider_effort is None, "ephemeral": True, "allow_provider_model_fallback": False, "native_internal_transport_policy": "installed_default_no_custom_provider_override", "default_native_endpoint": True, "custom_provider_override": False, "proxy_layer": False, "tools_and_features_off": True, "profile_loader": "CODEX_HOME", "response_utf8_limit": config.max_response_utf8_bytes}
        end, output_hash = time.perf_counter_ns(), sha256_bytes(text.encode("utf-8")); timing = {"started_perf_counter_ns": run.started_ns, "finished_perf_counter_ns": end, "elapsed_perf_counter_ns": max(0, end - run.started_ns)}; input_hash = sha256_bytes(input_raw)
        report = {"status": "PASS_NATIVE_INFERENCE", "stage": "completed", "failure_code": None, "turn_start_attempted": True, "turn_start_sent": True, "turn_start_send_state": "sent", "turn_started": True, "attempted_model_call": True, "text_returned": True, "usage": copy.deepcopy(usage), "timing": timing, "config": copy.deepcopy(safe_config), "input_sha256": input_hash, "output_sha256": output_hash, "artifact_sha256": {"native_binary": config.pins.native_binary_sha256, "catalog": config.pins.catalog_sha256, "prompt": config.pins.prompt_sha256, "schema": config.pins.schema_sha256, "rpc_template": config.pins.rpc_template_sha256}, "native_event_count": len(run.events), "raw_error_persisted": False}
        return NativeInferenceResult(text, usage, timing, safe_config, input_hash, output_hash, True, True, True, report)
    except NativeInferenceError: raise
    except (ValueError, TypeError, json.JSONDecodeError, jsonschema.ValidationError, RuntimeError) as exc:
        raise _fail(run, _safe_code(str(exc), "native_validation_or_transport_failure")) from None
    except OSError:
        detail = reader.detail() if reader is not None else ""; cause = _startup_cause(detail)
        if cause: run.local_startup_cause = cause
        raise _fail(run, cause if cause == "reserved_provider_override" else "native_process_start_failed") from None
    finally:
        if process is not None: _shutdown(process)
