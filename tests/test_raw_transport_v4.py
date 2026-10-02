from __future__ import annotations

import csv
import contextlib
import base64
import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.raw_news_v4 import (  # noqa: E402
    ArchiveSpec,
    FIELD_QUARANTINE_READER_POLICY,
    RawNewsError,
    _chunk_tick,
    archive_specs_from_freeze,
    canonical_json_bytes,
    main,
    materialize_split,
    parse_archive,
    verify_frozen_pins,
)


EXP = ROOT / "experiments" / "LAB-001-market-loom"
FREEZE = EXP / "manifests" / "raw-news-v4-s10-freeze.json"
FREEZE_SHA256 = "34ca2c5e35781a0c04b3232a5e134f428704b454eeb44b7cc25ffbac6a88f4ba"


def make_row(provider: str, title: str = "Intel reports growth", url: str = "https://example.test/intel") -> list[str]:
    row = [""] * 27
    row[0] = provider
    row[3] = "Example Source"
    row[4] = url
    row[26] = f"<PAGE_TITLE>{title}</PAGE_TITLE>"
    return row


def write_archive(path: Path, rows: list[list[str]], *, invalid_utf8: bool = False, member: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if invalid_utf8:
        payload = b"provider\t" + b"\xff\n"
    else:
        handle = io.StringIO(newline="")
        writer = csv.writer(handle, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\", lineterminator="\n")
        writer.writerows(rows)
        payload = handle.getvalue().encode("utf-8")
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(member or "20240126141500.gkg.csv", payload)


def write_raw_archive(path: Path, lines: list[bytes], *, member: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(member, b"".join(lines))


class RawTransportV4Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.specs = archive_specs_from_freeze(
            FREEZE, repo_root=ROOT, expected_freeze_sha256=FREEZE_SHA256, split="development"
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def archive_map(self, rows_by_index: dict[int, list[list[str]]] | None = None) -> dict[str, Path]:
        rows_by_index = rows_by_index or {}
        result: dict[str, Path] = {}
        for index, spec in enumerate(self.specs):
            path = self.root / f"{spec.stamp}.gkg.csv.zip"
            write_archive(path, rows_by_index.get(index, []), member=f"{spec.stamp}.gkg.csv")
            result[spec.stamp] = path
        manifest = {
            "schema_version": 1,
            "status": "completed",
            "freeze_manifest_sha256": FREEZE_SHA256,
            "split": "development",
            "archive_count": len(result),
            "archives": [
                {
                    "status": "synthetic",
                    "split": "development",
                    "stamp": spec.stamp,
                    "sha256": hashlib.sha256(result[spec.stamp].read_bytes()).hexdigest(),
                    "member": f"{spec.stamp}.gkg.csv",
                    "bytes": result[spec.stamp].stat().st_size,
                }
                for spec in self.specs
            ],
        }
        manifest_path = self.root / "out" / "acquisition" / "manifest.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_bytes(canonical_json_bytes(manifest))
        return result

    def amended_freeze(self) -> tuple[Path, str]:
        envelope = json.loads(FREEZE.read_text(encoding="utf-8"))
        envelope.update(
            {
                "kind": "complete_S10_scientific_freeze_amendment",
                "decision": "D-054",
                "selected_content_opened_before_freeze": True,
                "raw_reader_policy": FIELD_QUARANTINE_READER_POLICY,
                "original_freeze_sha256": FREEZE_SHA256,
                "acquisition_manifest_sha256": hashlib.sha256(
                    (self.root / "out" / "acquisition" / "manifest.json").read_bytes()
                ).hexdigest(),
            }
        )
        envelope["pins"]["src/labflybain/raw_news_v4.py"] = hashlib.sha256(
            (ROOT / "src" / "labflybain" / "raw_news_v4.py").read_bytes()
        ).hexdigest()
        envelope["pins"]["experiments/LAB-001-market-loom/RAW_READER_AMENDMENT_V4.md"] = hashlib.sha256(
            (ROOT / "experiments" / "LAB-001-market-loom" / "RAW_READER_AMENDMENT_V4.md").read_bytes()
        ).hexdigest()
        path = self.root / "amended-freeze.json"
        path.write_bytes(canonical_json_bytes(envelope))
        return path, hashlib.sha256(path.read_bytes()).hexdigest()

    def test_freeze_pins_and_exact_record_shape(self):
        verified = verify_frozen_pins(ROOT, FREEZE, expected_freeze_sha256=FREEZE_SHA256)
        self.assertEqual(verified["decision"], "D-052")
        spec = self.specs[0]
        path = self.root / spec.filename
        write_archive(path, [[*make_row(" provider-1 ", "Intel opens a new plant")]], member=f"{spec.stamp}.gkg.csv")
        records = parse_archive(path, spec)
        self.assertEqual(len(records), 1)
        self.assertEqual(tuple(records[0]), ("record_id", "observed_at_utc", "source", "title", "url", "text"))
        self.assertEqual(records[0]["observed_at_utc"], spec.observed_at_utc)
        self.assertEqual(records[0]["source"], "Example Source")
        self.assertEqual(records[0]["title"], "Intel opens a new plant")
        self.assertIsNone(records[0]["text"])
        self.assertNotIn("INTC", records[0])

    def test_freeze_envelope_requires_expected_hash_and_s20_contract(self):
        with self.assertRaisesRegex(RawNewsError, "freeze_manifest_hash_mismatch"):
            verify_frozen_pins(ROOT, FREEZE, expected_freeze_sha256="0" * 64)
        envelope = json.loads(FREEZE.read_text(encoding="utf-8"))
        for key, value, code in (
            ("schema_version", 2, "freeze_schema_version_invalid"),
            ("state_transition", "S09_to_S10", "freeze_state_transition_invalid"),
            ("gold_contestant_holdout_opened_before_freeze", True, "freeze_holdout_preopened"),
        ):
            candidate = self.root / f"freeze-{key}.json"
            envelope[key] = value
            candidate.write_bytes(canonical_json_bytes(envelope))
            expected = hashlib.sha256(candidate.read_bytes()).hexdigest()
            with self.assertRaisesRegex(RawNewsError, code):
                verify_frozen_pins(ROOT, candidate, expected_freeze_sha256=expected)
            envelope = json.loads(FREEZE.read_text(encoding="utf-8"))

    def test_original_freeze_remains_strict_and_amendment_is_explicit(self):
        with self.assertRaisesRegex(RawNewsError, "freeze_manifest_not_D054"):
            verify_frozen_pins(
                ROOT,
                FREEZE,
                expected_freeze_sha256=FREEZE_SHA256,
                parser_policy=FIELD_QUARANTINE_READER_POLICY,
            )
        self.archive_map()
        amended, digest = self.amended_freeze()
        verified = verify_frozen_pins(
            ROOT,
            amended,
            expected_freeze_sha256=digest,
            parser_policy=FIELD_QUARANTINE_READER_POLICY,
        )
        self.assertEqual(verified["decision"], "D-054")
        self.assertEqual(verified["parser_policy"], FIELD_QUARANTINE_READER_POLICY)

    def test_field_reader_quarantines_bad_required_rows_and_keeps_opaque_extras(self):
        archives = self.archive_map()
        spec = self.specs[0]
        valid = make_row(" provider-field ", "Intel reports growth")
        valid[26] = "<PAGE_TITLE>Intel reports growth</PAGE_TITLE><UNUSED>" + "\xff"
        valid_line = "\t".join(valid).encode("utf-8", "surrogatepass")
        # The invalid byte belongs to an opaque, unused field and must not be decoded.
        valid_line = b"\t".join(
            [
                b" provider-field ",
                *([b""] * 2),
                b"Example Source",
                b"https://example.test/intel",
                *([b""] * 21),
                b"<PAGE_TITLE>Intel reports growth</PAGE_TITLE><UNUSED>\xff",
            ]
        ) + b"\n"
        malformed_line = b"broken\trow\n"
        invalid_title = make_row("provider-bad-title", "Intel bad")
        invalid_title[26] = "<PAGE_TITLE>".encode() + b"\xff</PAGE_TITLE>"
        invalid_title_line = b"\t".join(
            [field.encode("utf-8") if isinstance(field, str) else field for field in invalid_title]
        ) + b"\n"
        write_raw_archive(
            archives[spec.stamp],
            [valid_line, malformed_line, invalid_title_line],
            member=f"{spec.stamp}.gkg.csv",
        )
        acquisition = json.loads((self.root / "out" / "acquisition" / "manifest.json").read_text(encoding="utf-8"))
        acquisition["archives"][0]["sha256"] = hashlib.sha256(archives[spec.stamp].read_bytes()).hexdigest()
        (self.root / "out" / "acquisition" / "manifest.json").write_bytes(canonical_json_bytes(acquisition))
        amended, digest = self.amended_freeze()
        manifest = materialize_split(
            split="development",
            archive_paths=archives,
            freeze_manifest=amended,
            repo_root=ROOT,
            data_root=self.root / "out",
            expected_freeze_sha256=digest,
            parser_policy=FIELD_QUARANTINE_READER_POLICY,
        )
        self.assertEqual(manifest["parser_policy"], FIELD_QUARANTINE_READER_POLICY)
        self.assertEqual(manifest["quarantine_count"], 2)
        quarantine = [
            json.loads(line)
            for line in (self.root / "out" / "development" / "quarantine.jsonl").read_bytes().splitlines()
        ]
        self.assertEqual({entry["reason"] for entry in quarantine}, {"malformed_structure", "invalid_required_utf8"})
        provenance = json.loads((self.root / "out" / "development" / "provenance.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(base64.b64decode(provenance["original_line_base64"]), valid_line)

    def test_archive_member_and_acquisition_hash_are_bound(self):
        spec = self.specs[0]
        wrong_member = self.root / spec.filename
        write_archive(wrong_member, [make_row("provider-1")], member="wrong.gkg.csv")
        with self.assertRaisesRegex(RawNewsError, "archive_member_mismatch"):
            parse_archive(wrong_member, spec)

        rows = self.archive_map({0: [make_row("provider-original")]})
        write_archive(rows[spec.stamp], [make_row("provider-replaced")], member=f"{spec.stamp}.gkg.csv")
        with self.assertRaisesRegex(RawNewsError, "archive_hash_mismatch"):
            materialize_split(
                split="development", archive_paths=rows,
                freeze_manifest=FREEZE, repo_root=ROOT, data_root=self.root / "out",
                expected_freeze_sha256=FREEZE_SHA256,
            )
        failed = json.loads((self.root / "out" / "development" / "manifest.failed.json").read_text(encoding="utf-8"))
        self.assertEqual(failed["error_code"], "archive_hash_mismatch")

    def test_cli_reports_safe_error_code_without_traceback(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main([
                "materialize",
                "--repo-root", str(ROOT),
                "--freeze", str(FREEZE),
                "--data-root", str(self.root / "out"),
                "--expected-freeze-sha256", "0" * 64,
                "--split", "development",
            ])
        self.assertEqual(status, 2)
        self.assertEqual(json.loads(output.getvalue()), {"error_code": "freeze_manifest_hash_mismatch", "status": "failed"})

    def test_provider_id_preserves_non_ascii_utf8_bytes_after_ascii_trim(self):
        spec = self.specs[0]
        path = self.root / spec.filename
        provider_id = "  édition-来源  "
        write_archive(path, [make_row(provider_id)], member=f"{spec.stamp}.gkg.csv")
        records = parse_archive(path, spec)
        expected_id = hashlib.sha256(
            b"gdelt-gkg-v2\0" + "édition-来源".encode("utf-8")
        ).hexdigest()
        self.assertEqual(records[0]["record_id"], expected_id)

    def test_quote_characters_are_preserved_by_strict_tsv_reader(self):
        spec = self.specs[0]
        path = self.root / spec.filename
        title = 'Intel reports "quoted" growth'
        row = make_row("provider-quoted", title)
        path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(f"{spec.stamp}.gkg.csv", ("\t".join(row) + "\n").encode("utf-8"))
        records = parse_archive(path, spec)
        self.assertEqual(records[0]["title"], title)

    def test_identical_provider_duplicate_keeps_earliest_and_all_ticks_exist(self):
        rows = {0: [make_row("same-provider")], 1: [make_row("same-provider")]}
        manifest = materialize_split(
            split="development", archive_paths=self.archive_map(rows),
            freeze_manifest=FREEZE, repo_root=ROOT, data_root=self.root / "out", expected_freeze_sha256=FREEZE_SHA256,
        )
        self.assertEqual(manifest["retained_record_count"], 1)
        self.assertEqual(manifest["duplicate_provider_rows_removed"], 1)
        self.assertEqual(manifest["required_tick_count"], 40)
        lines = (self.root / "out" / "development" / "feed.jsonl").read_bytes().splitlines()
        self.assertEqual(len(lines), 40)
        self.assertEqual(sum(len(json.loads(line)["records"]) for line in lines), 1)
        for line in lines:
            payload = json.loads(line)
            self.assertLessEqual(len(canonical_json_bytes(payload["records"])), 48_000)
            self.assertEqual(set(payload), {"final_chunk", "observed_at_utc", "records", "tick_id"})
            self.assertNotIn("tick_end_utc", payload)
        archive_meta = json.loads((self.root / "out" / "development" / "archive_meta.json").read_text(encoding="utf-8"))
        self.assertEqual(len(archive_meta), 40)
        self.assertTrue(all(set(item) == {"stamp", "sha256", "member", "bytes"} for item in archive_meta))
        provenance = json.loads((self.root / "out" / "development" / "provenance.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(set(provenance["original_fields"]), {"provider_id_raw", "source_raw", "url_raw", "extras_raw"})

    def test_empty_tick_chunks_use_exact_administrative_contract(self):
        chunks = _chunk_tick([], self.specs[0].observed_at_utc, 48_000)
        payload = json.loads(chunks[0])
        self.assertEqual(set(payload), {"final_chunk", "observed_at_utc", "records", "tick_id"})
        self.assertTrue(payload["final_chunk"])
        self.assertEqual(payload["tick_id"], self.specs[0].observed_at_utc)
        self.assertEqual(payload["records"], [])
        self.assertEqual(canonical_json_bytes(payload["records"]), b"[]\n")

    def test_conflicting_provider_payload_fails_and_writes_failed_manifest(self):
        rows = {0: [make_row("same-provider", "Intel opens a plant")], 1: [make_row("same-provider", "Intel closes a plant")]}
        with self.assertRaisesRegex(RawNewsError, "conflicting_provider_payload"):
            materialize_split(
                split="development", archive_paths=self.archive_map(rows),
                freeze_manifest=FREEZE, repo_root=ROOT, data_root=self.root / "out", expected_freeze_sha256=FREEZE_SHA256,
            )
        failed = json.loads((self.root / "out" / "development" / "manifest.failed.json").read_text(encoding="utf-8"))
        self.assertEqual(failed["status"], "failed")
        self.assertEqual(failed["error_code"], "conflicting_provider_payload")
        self.assertFalse((self.root / "out" / "development" / "manifest.json").exists())

    def test_conflict_is_checked_before_surface_admission(self):
        rows = {
            0: [make_row("same-provider", "Unrelated bulletin", "https://example.test/unrelated")],
            1: [make_row("same-provider", "Intel opens a plant")],
        }
        with self.assertRaisesRegex(RawNewsError, "conflicting_provider_payload"):
            materialize_split(
                split="development", archive_paths=self.archive_map(rows),
                freeze_manifest=FREEZE, repo_root=ROOT, data_root=self.root / "out", expected_freeze_sha256=FREEZE_SHA256,
            )

    def test_invalid_utf8_aborts_before_completed_manifest(self):
        spec = self.specs[0]
        path = self.root / spec.filename
        write_archive(path, [], invalid_utf8=True, member=f"{spec.stamp}.gkg.csv")
        with self.assertRaisesRegex(RawNewsError, "archive_utf8_invalid"):
            parse_archive(path, spec)

    def test_low_level_download_requires_fresh_freeze_pin_verification(self):
        from labflybain.raw_news_v4 import download_archive

        with self.assertRaisesRegex(RawNewsError, "freeze_pin_verification_required"):
            download_archive(self.specs[0], self.root)

    def test_singleton_overflow_fails_without_truncation(self):
        record = {
            "record_id": "a" * 64,
            "observed_at_utc": self.specs[0].observed_at_utc,
            "source": "Example Source",
            "title": "Intel " + ("x" * 48_000),
            "url": "https://example.test/intel",
            "text": None,
        }
        with self.assertRaisesRegex(RawNewsError, "singleton_record_overflow"):
            _chunk_tick([record], self.specs[0].observed_at_utc, 48_000)

    def test_canonical_json_is_sorted_compact_utf8_lf(self):
        payload = canonical_json_bytes({"z": "é", "a": [1, True]})
        self.assertEqual(payload, '{"a":[1,true],"z":"é"}\n'.encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
