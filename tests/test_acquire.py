from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.acquire import SourceArtifact, write_source_manifest
from labflybain.common import sha256_file


class AcquireTests(unittest.TestCase):
    def test_sha256_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.bin"
            path.write_bytes(b"abc")
            self.assertEqual(
                sha256_file(path),
                "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            )

    def test_source_manifest_uses_repo_relative_path_when_base_is_given(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            raw = base / "data" / "raw" / "x.bin"
            raw.parent.mkdir(parents=True)
            raw.write_bytes(b"abc")
            artifact = SourceArtifact(
                url="https://example.test/x.bin",
                local_path=str(raw),
                byte_size=3,
                sha256=sha256_file(raw),
                expected_sha256=None,
                verified=True,
            )
            manifest = base / "manifest.json"
            write_source_manifest(manifest, [artifact], base_dir=base)
            payload = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(
                Path(payload["artifacts"][0]["local_path"]),
                Path("data") / "raw" / "x.bin",
            )


if __name__ == "__main__":
    unittest.main()
