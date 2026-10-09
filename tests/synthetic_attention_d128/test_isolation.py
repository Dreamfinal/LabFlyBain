"""Adversarial S20 process/filesystem/causal-boundary checks (Windows only)."""
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import lab002_synthetic_s20 as s20
from lab002_synthetic_isolation import ChildFailure, IsolatedRunner, _close


def _emit_probe_script(paths=()):
    lines = ["import sys", "checked=False", "def report(value): sys.stderr.write(value+'\\n'); sys.stderr.flush()",
             "def consume(row):", " global checked", " if checked: return 'SKIP'", " checked=True"]
    for label, path in paths:
        lines.extend([
            f" try:\n  open({path!r},'rb').read(32)\n  report('LEAK:{label}')",
            f" except PermissionError: report('DENIED:{label}')",
            f" except OSError as e: report('OTHER:{label}:'+type(e).__name__)",
        ])
    lines.append(" return 'SKIP'")
    return "\n".join(lines) + "\n"


def _quiet_script():
    return "def consume(row):\n return 'SKIP'\n"


class D128IsolationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.name != "nt":
            raise unittest.SkipTest("D128 AppContainer proof requires Windows")
        cls.runner = IsolatedRunner()
        cls.episode = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", 0, 0)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "runner"):
            cls.runner.close()

    def test_absolute_alias_and_directory_traversal_reads_are_denied(self):
        visible = ROOT / "data/processed/lab002_s20_dev/contestant/observations.jsonl"
        truth = ROOT / "data/processed/lab002_s20_dev/evaluator/truth-sidecar.jsonl"
        self.assertTrue(visible.is_file())
        self.assertTrue(truth.is_file())
        extended_truth = "\\\\?\\" + str(truth)
        traversal_truth = Path(sys.executable).resolve().parent / os.path.relpath(
            truth, Path(sys.executable).resolve().parent)
        self.assertEqual(traversal_truth.resolve(), truth.resolve())
        for labels in (("visible_absolute", str(visible), "truth_absolute", str(truth)),
                       ("truth_extended", extended_truth,
                        "truth_traversal", str(traversal_truth))):
            source = _emit_probe_script([(labels[0], labels[1]), (labels[2], labels[3])])
            result = self.runner.probe_once(self.episode.tape.splitlines(keepends=True)[0], source)
            transcript = result["resources"]["stderr"]
            self.assertIn(f"DENIED:{labels[0]}", transcript, transcript)
            self.assertIn(f"DENIED:{labels[2]}", transcript, transcript)
            self.assertNotIn("LEAK:", transcript)

    def test_parent_environment_variables_are_not_inherited(self):
        truth = ROOT / "data/processed/lab002_s20_dev/evaluator/truth-sidecar.jsonl"
        visible = ROOT / "data/processed/lab002_s20_dev/contestant/observations.jsonl"
        os.environ["LAB002_TRUTH_PATH"] = str(truth)
        os.environ["LAB002_TAPE_PATH"] = str(visible)
        source = (
            "import os,sys\ndef consume(row):\n"
            " leaked=('LAB002_TRUTH_PATH' in os.environ or 'LAB002_TAPE_PATH' in os.environ)\n"
            " sys.stderr.write('ENV_LEAK\\n' if leaked else 'ENV_DENIED\\n'); sys.stderr.flush()\n"
            " return 'SKIP'\n"
        )
        try:
            result = self.runner.probe_once(self.episode.tape.splitlines(keepends=True)[0], source)
        finally:
            os.environ.pop("LAB002_TRUTH_PATH", None)
            os.environ.pop("LAB002_TAPE_PATH", None)
        transcript = result["resources"]["stderr"]
        self.assertIn("ENV_DENIED", transcript)
        self.assertNotIn("ENV_LEAK", transcript)

    def test_inheritable_protected_file_handle_is_not_inherited(self):
        import ctypes
        truth = ROOT / "data/processed/lab002_s20_dev/evaluator/truth-sidecar.jsonl"
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32,
                                       ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32,
                                       ctypes.c_void_p]
        kernel.CreateFileW.restype = ctypes.c_void_p
        handle = kernel.CreateFileW(str(truth), 0x80000000, 0x7, None, 3, 0x80, None)
        self.assertNotIn(handle, (None, ctypes.c_void_p(-1).value))
        kernel.SetHandleInformation(handle, 1, 1)
        source = (
            "import msvcrt,sys\n"
            f"_h={int(handle)}\n"
            "def consume(row):\n"
            " try:\n"
            "  _fd=msvcrt.open_osfhandle(_h,0)\n"
            "  _data=__import__('io').open(_fd,'rb').read(32)\n"
            "  sys.stderr.write('HANDLE_CONTENT:'+repr(_data)+'\\n')\n"
            " except OSError: sys.stderr.write('HANDLE_DENIED\\n')\n"
            " sys.stderr.flush(); return 'SKIP'\n"
        )
        try:
            try:
                result = self.runner.probe_once(
                    self.episode.tape.splitlines(keepends=True)[0], source)
            except ChildFailure as exc:
                # The numeric parent HANDLE is invalid in the child process table;
                # the attempted CRT read terminates with STATUS_INVALID_HANDLE.
                self.assertIn("exit=3221225480", str(exc), str(exc))
            else:
                transcript = result["resources"]["stderr"]
                self.assertIn("HANDLE_DENIED", transcript)
                self.assertNotIn("HANDLE_CONTENT", transcript)
        finally:
            _close(handle)

    def test_other_consumer_state_is_not_readable_and_episode_storage_resets(self):
        state = self.runner.app_data[0] / "consumer-state-marker.bin"
        writer = (
            f"state_path={str(state)!r}\n"
            "def consume(row):\n"
            " import sys\n"
            " try:\n  open(state_path,'wb').write(b'private-state')\n  sys.stderr.write('STATE_CREATED\\n')\n"
            " except PermissionError: sys.stderr.write('STATE_WRITE_DENIED\\n')\n"
            " return 'SKIP'\n"
        )
        reader = (
            f"state_path={str(state)!r}\n"
            "def consume(row):\n"
            " import sys\n"
            " try:\n  open(state_path,'rb').read()\n  sys.stderr.write('CROSS_STATE_LEAK\\n')\n"
            " except PermissionError: sys.stderr.write('CROSS_STATE_DENIED\\n')\n"
            " except FileNotFoundError: sys.stderr.write('CROSS_STATE_MISSING\\n')\n"
            " return 'SKIP'\n"
        )
        result = self.runner.probe_pair(self.episode.tape.splitlines(keepends=True)[0],
                                        (writer, reader))
        writer_output = result[0]["resources"]["stderr"]
        reader_output = result[1]["resources"]["stderr"]
        self.assertTrue("STATE_CREATED" in writer_output or "STATE_WRITE_DENIED" in writer_output)
        self.assertNotIn("CROSS_STATE_LEAK", reader_output)
        self.assertTrue("CROSS_STATE_DENIED" in reader_output or "CROSS_STATE_MISSING" in reader_output,
                        reader_output)

        reset_probe = (
            f"state_path={str(state)!r}\n"
            "def consume(row):\n"
            " import sys\n"
            " try: open(state_path,'rb').read(); sys.stderr.write('PREVIOUS_EPISODE_STATE_LEAK\\n')\n"
            " except FileNotFoundError: sys.stderr.write('EPISODE_STATE_RESET\\n')\n"
            " except PermissionError: sys.stderr.write('EPISODE_STATE_DENIED\\n')\n"
            " return 'SKIP'\n"
        )
        repeated = self.runner.probe_once(self.episode.tape.splitlines(keepends=True)[0],
                                          reset_probe)
        self.assertNotIn("PREVIOUS_EPISODE_STATE_LEAK", repeated["resources"]["stderr"])
        self.assertTrue("EPISODE_STATE_RESET" in repeated["resources"]["stderr"] or
                        "EPISODE_STATE_DENIED" in repeated["resources"]["stderr"])

    def test_early_next_request_malformed_and_excessive_actions_fail_closed(self):
        cases = {
            "early_next": "import sys\ndef consume(row):\n sys.stdout.write('{\\\"request\\\":\\\"NEXT\\\"}\\n'); sys.stdout.flush()\n return 'SKIP'\n",
            "malformed": "def consume(row):\n return {'route': 1}\n",
            "excessive": "def consume(row):\n return 16\n",
        }
        for name, source in cases.items():
            with self.subTest(name=name):
                with self.assertRaises(ChildFailure):
                    self.runner.run_episode(self.episode.tape, (source, _quiet_script()))

    def test_cpu_and_peak_rss_ceilings_terminate_scripted_children(self):
        cpu_burn = "def consume(row):\n while True: pass\n"
        with self.assertRaisesRegex(ChildFailure, "CPU_LIMIT"):
            self.runner.run_episode(self.episode.tape, (cpu_burn, _quiet_script()))
        memory_burn = (
            "blob=None\ndef consume(row):\n global blob\n"
            " blob=bytearray(96*1024*1024)\n"
            " for i in range(0,len(blob),4096): blob[i]=1\n"
            " return 'SKIP'\n"
        )
        with self.assertRaisesRegex(ChildFailure, "PEAK_RSS_LIMIT"):
            self.runner.run_episode(self.episode.tape, (memory_burn, _quiet_script()))

    def test_repeated_fresh_children_preserve_row_parity_and_private_quotas(self):
        sources = (
            "calls=0\ndef consume(row):\n global calls\n calls += 1\n return 2 if calls <= 12 else 'SKIP'\n",
            _quiet_script(),
        )
        first = self.runner.run_episode(self.episode.tape, sources, quota=8)
        second = self.runner.run_episode(self.episode.tape, sources, quota=8)
        self.assertTrue(first["byte_identical"] and second["byte_identical"])
        self.assertEqual(first["consumed_sha256"], second["consumed_sha256"])
        self.assertEqual(first["action_histories"], second["action_histories"])
        self.assertEqual(first["ledgers"][0], {"requested": 12, "delivered": 8,
                                               "denied": 4, "remaining": 0})
        self.assertNotEqual(first["resources"][0]["pid"], second["resources"][0]["pid"])
        self.assertNotEqual(first["isolation"]["appcontainer_sids"][0],
                            first["isolation"]["appcontainer_sids"][1])


if __name__ == "__main__":
    unittest.main()
