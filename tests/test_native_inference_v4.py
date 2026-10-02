from __future__ import annotations

import hashlib
import json
import queue
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.native_inference_v4 import (  # noqa: E402
    ArtifactPins,
    NativeInferenceConfig,
    NativeInferenceError,
    invoke,
)


_STOP = object()


class _FakeStdout:
    def __init__(self, events: queue.Queue[Any]) -> None:
        self._events = events

    def __iter__(self):
        return self

    def __next__(self) -> str:
        event = self._events.get()
        if event is _STOP:
            raise StopIteration
        return json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n"


class _FakeStderr:
    def __init__(self, lines: list[str]) -> None:
        self._lines = iter(lines)

    def __iter__(self):
        return self

    def __next__(self) -> str:
        return next(self._lines)


class _FakeStdin:
    def __init__(self, process: "_FakeProcess") -> None:
        self.process = process

    def write(self, line: str) -> int:
        message = json.loads(line)
        if self.process.mode == "send_failure" and message.get("method") == "turn/start":
            raise RuntimeError("sensitive body-send detail")
        self.process.messages.append(message)
        self.process.handle(self.process.messages[-1])
        return len(line)

    def flush(self) -> None:
        return None


class _FakeProcess:
    def __init__(self, mode: str) -> None:
        self.mode = mode
        self.events: queue.Queue[Any] = queue.Queue()
        self.stdout = _FakeStdout(self.events)
        self.stderr = _FakeStderr(
            ["configuration error: reserved built-in openai provider override\n"]
            if mode == "reserved_startup"
            else []
        )
        self.stdin = _FakeStdin(self)
        self.messages: list[dict[str, Any]] = []
        self.returncode = 0
        self._stopped = False

        if mode == "reserved_startup":
            self.events.put(_STOP)

    def handle(self, message: dict[str, Any]) -> None:
        method = message.get("method")
        if method == "initialize":
            self.emit({"jsonrpc": "2.0", "id": 1, "result": {}})
            return
        if method == "thread/start":
            params = message["params"]
            self.emit(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "result": {
                        "thread": {"id": "thread-test"},
                        "model": params["model"],
                        "reasoningEffort": "high",
                        "instructionSources": [],
                    },
                }
            )
            return
        if method != "turn/start":
            return
        params = message["params"]
        self.emit(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "result": {"turn": {"id": "turn-test"}},
            }
        )
        if self.mode == "incomplete":
            self.emit(
                {
                    "method": "turn/completed",
                    "params": {"turn": {"id": "turn-test", "status": "failed"}},
                }
            )
            return
        output = (
            '{"answer":"ok","private_state":"{}"}'
            if self.mode != "schema_invalid"
            else '{"answer":7,"private_state":"{}"}'
        )
        self.emit(
            {
                "method": "item/completed",
                "params": {
                    "turnId": "turn-test",
                    "item": {"type": "agentMessage", "text": output},
                },
            }
        )
        usage = {"inputTokens": 3, "outputTokens": 2, "totalTokens": 5}
        if self.mode == "missing_total":
            usage.pop("outputTokens")
        elif self.mode == "missing_optional_total":
            usage.pop("totalTokens")
        provider_model = "gpt-6-astra" if self.mode == "provider_conflict" else params["model"]
        self.emit(
            {
                "method": "rawResponse/completed",
                "params": {
                    "turnId": "turn-test",
                    "usage": usage,
                    "model": provider_model,
                    "effort": "high",
                },
            }
        )
        self.emit(
            {
                "method": "turn/completed",
                "params": {"turn": {"id": "turn-test", "status": "completed"}},
            }
        )

    def emit(self, event: dict[str, Any]) -> None:
        self.events.put(event)

    def terminate(self) -> None:
        if not self._stopped:
            self._stopped = True
            self.events.put(_STOP)

    def kill(self) -> None:
        self.terminate()

    def wait(self, timeout: float | None = None) -> int:
        return self.returncode


class _FakeFactory:
    def __init__(self, mode: str = "success") -> None:
        self.mode = mode
        self.calls: list[dict[str, Any]] = []
        self.processes: list[_FakeProcess] = []

    def __call__(self, args: list[str], **kwargs: Any) -> _FakeProcess:
        process = _FakeProcess(self.mode)
        self.processes.append(process)
        self.calls.append({"args": args, **kwargs})
        return process


class NativeInferenceV4Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _fixture(self, model: str = "gpt-6-luna", catalog_models: list[dict[str, Any]] | None = None):
        binary = self.root / "codex.exe"
        binary.write_bytes(b"offline-native-binary")
        catalog = self.root / "catalog.json"
        catalog.write_text(
            json.dumps({"models": catalog_models or [{"slug": model, "supported_reasoning_levels": [{"effort": "high"}]}]}),
            encoding="utf-8",
        )
        prompt = self.root / "prompt.md"
        prompt.write_text("exact supplied instructions\n", encoding="utf-8")
        schema = self.root / "schema.json"
        schema.write_text(
            json.dumps(
                {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["answer", "private_state"],
                    "properties": {"answer": {"type": "string"}, "private_state": {"type": "string"}},
                }
            ),
            encoding="utf-8",
        )
        rpc = self.root / "verified-rpc-sent.jsonl"
        thread_config = {
            "model": "gpt-6-luna",
            "model_reasoning_effort": "high",
            "model_catalog_json": "catalog.json",
            "project_doc_max_bytes": 0,
            "project_root_markers": [],
            "include_permissions_instructions": False,
            "include_apps_instructions": False,
            "include_environment_context": False,
            "include_collaboration_mode_instructions": False,
            "features": {"shell_tool": False, "apps": False, "skip_host_skill_discovery": True},
        }
        thread_params = {
            "model": "gpt-6-luna",
            "modelProvider": "openai",
            "cwd": "unused",
            "allowProviderModelFallback": False,
            "sandbox": "read-only",
            "ephemeral": True,
            "baseInstructions": "unused",
            "developerInstructions": "",
            "selectedCapabilityRoots": [],
            "runtimeWorkspaceRoots": ["unused"],
            "environments": [],
            "dynamicTools": [],
            "approvalPolicy": "never",
            "config": thread_config,
        }
        turn_params = {
            "threadId": "unused",
            "input": [],
            "model": "gpt-6-luna",
            "effort": "high",
            "summary": "auto",
            "outputSchema": {},
            "cwd": "unused",
            "environments": [],
            "runtimeWorkspaceRoots": ["unused"],
            "sandboxPolicy": {"type": "readOnly", "networkAccess": False},
        }
        rpc.write_text(
            "\n".join(
                json.dumps(record, separators=(",", ":"))
                for record in (
                    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                    {"jsonrpc": "2.0", "method": "initialized", "params": {}},
                    {"jsonrpc": "2.0", "id": 2, "method": "thread/start", "params": thread_params},
                    {"jsonrpc": "2.0", "id": 3, "method": "turn/start", "params": turn_params},
                )
            )
            + "\n",
            encoding="utf-8",
        )
        digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
        config = NativeInferenceConfig(
            model=model,
            native_binary=binary,
            profile_dir=self.root / "profile",
            catalog_path=catalog,
            prompt_path=prompt,
            schema_path=schema,
            rpc_template_path=rpc,
            empty_cwd=self.root / "empty-cwd",
            pins=ArtifactPins(digest(binary), digest(catalog), digest(prompt), digest(schema), digest(rpc)),
            watchdog_seconds=2.0,
        )
        return config

    def test_success_attests_effective_model_and_preserves_safe_controls(self):
        for model in ("gpt-6-luna", "gpt-6-astra"):
            with self.subTest(model=model):
                config = self._fixture(model)
                factory = _FakeFactory()
                result = invoke({"tick_id": "synthetic", "previous_state": ""}, config, popen_factory=factory)
                self.assertEqual(result.text, '{"answer":"ok","private_state":"{}"}')
                self.assertEqual(result.usage["totalTokens"], 5)
                self.assertTrue(result.turn_start_sent)
                self.assertTrue(result.turn_started)
                self.assertTrue(result.attempted_model_call)
                self.assertEqual(result.config["effective_model"], model)
                self.assertEqual(result.config["effective_effort"], "high")
                self.assertEqual(result.config["instruction_sources"], [])
                self.assertTrue(result.config["default_native_endpoint"])
                self.assertFalse(result.config["custom_provider_override"])
                self.assertFalse(result.config["proxy_layer"])
                self.assertEqual(len(factory.calls), 1)
                call = factory.calls[0]
                self.assertEqual(call["env"]["CODEX_HOME"], str(config.profile_dir))
                self.assertNotIn("HTTPS_PROXY", call["env"])
                self.assertNotIn("OPENAI_BASE_URL", call["env"])
                self.assertEqual(call["cwd"], str(config.empty_cwd))
                self.assertNotIn("model_provider", " ".join(call["args"]))
                self.assertNotIn("base_url", " ".join(call["args"]))
                process = factory.processes[0]
                thread = next(message for message in process.messages if message.get("method") == "thread/start")
                turn = next(message for message in process.messages if message.get("method") == "turn/start")
                self.assertEqual(thread["params"]["baseInstructions"], config.prompt_path.read_bytes().decode("utf-8"))
                self.assertEqual(thread["params"]["modelProvider"], "openai")
                self.assertEqual(turn["params"]["model"], model)
                self.assertEqual(turn["params"]["effort"], "high")
                self.assertEqual(turn["params"]["outputSchema"]["type"], "object")

    def test_astra_requires_an_actual_astra_catalog_entry(self):
        config = self._fixture("gpt-6-astra", [{"slug": "gpt-6-luna", "supported_reasoning_levels": [{"effort": "high"}]}])
        factory = _FakeFactory()
        with self.assertRaises(NativeInferenceError) as raised:
            invoke({"tick_id": "synthetic"}, config, popen_factory=factory)
        self.assertEqual(raised.exception.code, "catalog_model_missing_or_ambiguous")
        self.assertEqual(factory.calls, [])

    def test_known_input_output_usage_does_not_require_optional_total(self):
        config = self._fixture()
        result = invoke({"tick_id": "synthetic"}, config, popen_factory=_FakeFactory("missing_optional_total"))
        self.assertEqual((result.usage["inputTokens"], result.usage["outputTokens"]), (3, 2))
        self.assertIsNone(result.usage["totalTokens"])

    def test_reserved_provider_startup_is_classified_before_turn_start(self):
        config = self._fixture()
        factory = _FakeFactory("reserved_startup")
        with self.assertRaises(NativeInferenceError) as raised:
            invoke({"tick_id": "synthetic"}, config, popen_factory=factory)
        error = raised.exception
        self.assertEqual(error.code, "reserved_provider_override")
        self.assertFalse(error.report["turn_start_attempted"])
        self.assertFalse(error.report["turn_started"])
        self.assertFalse(error.report["attempted_model_call"])
        self.assertNotIn("reserved built-in openai", json.dumps(error.report).lower())
        self.assertEqual(len(factory.calls), 1)

    def test_incomplete_usage_and_status_and_remote_conflict_fail_without_retry(self):
        for mode, expected in (
            ("missing_total", "usage_missing_total"),
            ("incomplete", "native_turn_incomplete"),
            ("provider_conflict", "provider_identity_conflict"),
        ):
            with self.subTest(mode=mode):
                config = self._fixture()
                factory = _FakeFactory(mode)
                with self.assertRaises(NativeInferenceError) as raised:
                    invoke({"tick_id": "synthetic"}, config, popen_factory=factory)
                self.assertEqual(raised.exception.code, expected)
                self.assertEqual(len(factory.calls), 1)
                self.assertTrue(raised.exception.report["turn_start_sent"])
                self.assertTrue(raised.exception.report["turn_started"])
                self.assertTrue(raised.exception.report["attempted_model_call"])

    def test_turn_body_send_failure_is_unknown_partial_and_never_retried(self):
        config = self._fixture()
        factory = _FakeFactory("send_failure")
        with self.assertRaises(NativeInferenceError) as raised:
            invoke({"tick_id": "synthetic"}, config, popen_factory=factory)
        error = raised.exception
        self.assertEqual(error.code, "native_send_unknown_partial")
        self.assertTrue(error.report["turn_start_attempted"])
        self.assertFalse(error.report["turn_start_sent"])
        self.assertEqual(error.report["turn_start_send_state"], "unknown_partial")
        self.assertFalse(error.report["turn_started"])
        self.assertNotIn("sensitive body-send detail", json.dumps(error.report))
        self.assertEqual(len(factory.calls), 1)

    def test_schema_and_empty_cwd_validation_happen_before_process(self):
        config = self._fixture()
        config.empty_cwd.mkdir()
        (config.empty_cwd / "leak.txt").write_text("project marker", encoding="utf-8")
        factory = _FakeFactory()
        with self.assertRaises(NativeInferenceError) as raised:
            invoke({"tick_id": "synthetic"}, config, popen_factory=factory)
        self.assertEqual(raised.exception.code, "cwd_not_empty")
        self.assertEqual(factory.calls, [])
        shutil.rmtree(config.empty_cwd)

        config = self._fixture()
        factory = _FakeFactory("schema_invalid")
        with self.assertRaises(NativeInferenceError) as raised:
            invoke({"tick_id": "synthetic"}, config, popen_factory=factory)
        self.assertEqual(raised.exception.code, "response_schema_invalid")


if __name__ == "__main__":
    unittest.main()
