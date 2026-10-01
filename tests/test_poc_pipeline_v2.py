from __future__ import annotations

import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.config import load_frozen_config_v2
from labflybain.poc_pipeline_v2 import (
    PocTargetEvent,
    acquire_sec_candidates_v2,
    build_episode_plan_v2,
    frozen_issuer_specs,
    materialize_episode_features_v2,
    parse_episode_pairs,
    validate_episode_plan_v2,
    validate_feature_dataset_v2,
    verify_selected_positive_headers_v2,
)
from labflybain.poc_v2 import PocNewsRecord
from labflybain.sec import SecSourceRecord


UTC = timezone.utc


class PocPipelineV2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = load_frozen_config_v2()
        self.goog = next(
            item for item in frozen_issuer_specs(self.config) if item.ticker == "GOOG"
        )
        self.event = PocTargetEvent(
            ticker="GOOG",
            cik=self.goog.cik,
            entity_id=self.goog.entity_id,
            target_form="8-K",
            t0_utc=datetime(2018, 7, 2, 10, 7, tzinfo=UTC),
            accessions=("0001-18-000001",),
            items=("2.02",),
            split="development",
        )

    @staticmethod
    def complete_loader(ticker, ticks):
        records = ()
        if ticks:
            records = (
                PocNewsRecord(
                    timestamp_utc=ticks[-1],
                    record_id=f"{ticker}|{ticks[-1].isoformat()}",
                    source="publisher.test",
                ),
            )
        manifest = tuple(
            {"stamp": tick.strftime("%Y%m%d%H%M%S"), "status": "available"}
            for tick in ticks
        )
        return records, manifest

    @staticmethod
    def missing_loader(ticker, ticks):
        records, manifest = PocPipelineV2Tests.complete_loader(ticker, ticks)
        if manifest:
            manifest = tuple(
                {"stamp": item["stamp"], "status": "not_cached"}
                if index == 0
                else item
                for index, item in enumerate(manifest)
            )
        return records, manifest

    def test_frozen_issuer_specs_match_protocol_and_baba_form(self):
        specs = frozen_issuer_specs(self.config)
        self.assertEqual(len(specs), 10)
        self.assertEqual(
            [item.ticker for item in specs],
            ["INTC", "GILD", "GOOG", "BABA", "BA", "DIS", "T", "WMT", "FDX", "MU"],
        )
        baba = next(item for item in specs if item.ticker == "BABA")
        self.assertEqual(baba.target_form, "6-K")
        self.assertEqual(self.goog.target_form, "8-K")



    def test_episode_plan_stops_scanning_after_pair_cap(self):
        events = tuple(
            PocTargetEvent(
                ticker="GOOG",
                cik=self.goog.cik,
                entity_id=self.goog.entity_id,
                target_form="8-K",
                t0_utc=datetime(2018, 2, 1 + index, 10, 7, tzinfo=UTC),
                accessions=(f"0001-18-00000{index}",),
                items=("2.02",),
                split="development",
            )
            for index in range(1, 8)
        )
        calls = []

        def counting_loader(ticker, ticks):
            calls.append((ticker, tuple(ticks)))
            return self.complete_loader(ticker, ticks)

        payload = build_episode_plan_v2(
            config=self.config,
            target_events=events,
            record_loader=counting_loader,
        )
        admitted = [
            row for row in payload["audit"]
            if row["status"] == "admitted_pair"
        ]
        self.assertEqual(len(admitted), 5)
        self.assertEqual(len(payload["pairs"]), 5)
        # Each admitted pair needs observability, positive-source, emitted
        # negative activity, and negative warmup availability. The 6th/7th
        # official events are not touched after the frozen pair cap is reached.
        self.assertEqual(len(calls), 20)

    def test_sec_candidate_acquisition_builds_8k_and_6k_manifest_offline(self):
        class FakeSecClient:
            def download(self, url, path, *, reuse_existing=True):
                path.parent.mkdir(parents=True, exist_ok=True)
                is_baba = "0001577552" in url
                payload = {
                    "filings": {
                        "recent": {
                            "form": ["6-K" if is_baba else "8-K"],
                            "items": ["" if is_baba else "2.02"],
                            "acceptanceDateTime": ["2018-06-15T12:00:00Z"],
                            "accessionNumber": [
                                "0001577552-18-000001"
                                if is_baba
                                else "0000000001-18-000001"
                            ],
                        },
                        "files": [],
                    }
                }
                path.write_text(json.dumps(payload), encoding="utf-8")
                return SecSourceRecord(
                    url=url,
                    local_path=str(path),
                    byte_size=path.stat().st_size,
                    sha256="fixture-sha",
                )

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            result = acquire_sec_candidates_v2(
                config=self.config,
                raw_root=base / "raw",
                target_manifest_path=base / "targets.json",
                source_manifest_path=base / "sources.json",
                client=FakeSecClient(),
            )
            self.assertEqual(result["issuer_count"], 10)
            self.assertEqual(result["target_candidates"], 10)
            manifest = json.loads(
                (base / "targets.json").read_text(encoding="utf-8")
            )
            forms = {
                row["ticker"]: row["target_form"]
                for row in manifest["events"]
            }
            self.assertEqual(forms["BABA"], "6-K")
            self.assertEqual(forms["GOOG"], "8-K")
            self.assertEqual(
                result["target_candidates_by_split"]["development"], 10
            )

    def test_episode_plan_admits_pair_without_model_evidence(self):
        payload = build_episode_plan_v2(
            config=self.config,
            target_events=(self.event,),
            record_loader=self.complete_loader,
        )
        self.assertEqual(len(payload["pairs"]), 1)
        self.assertEqual(payload["pairs"][0]["ticker"], "GOOG")
        admitted = [
            row for row in payload["audit"] if row["status"] == "admitted_pair"
        ]
        self.assertEqual(len(admitted), 1)
        self.assertFalse(payload["evidence_boundary"]["benchmark"])
        self.assertFalse(
            payload["evidence_boundary"]["holdout_model_performance_inspected"]
        )

    def test_missing_observable_source_fails_closed(self):
        payload = build_episode_plan_v2(
            config=self.config,
            target_events=(self.event,),
            record_loader=self.missing_loader,
        )
        self.assertEqual(payload["pairs"], [])
        statuses = {row["status"] for row in payload["audit"]}
        self.assertIn("observable_window_source_missing", statuses)



    def test_integrity_validators_accept_synthetic_materialized_dataset(self):
        payload = build_episode_plan_v2(
            config=self.config,
            target_events=(self.event,),
            record_loader=self.complete_loader,
        )
        plan_report = validate_episode_plan_v2(
            config=self.config,
            payload=payload,
            target_events=(self.event,),
        )
        self.assertTrue(plan_report["valid"], plan_report["errors"])

        pairs = parse_episode_pairs(payload["pairs"])
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            materialize_episode_features_v2(
                config=self.config,
                pairs=pairs,
                record_loader=self.complete_loader,
                processed_root=base / "processed",
                scaler_manifest_path=base / "scaler.json",
                feature_manifest_path=base / "features.json",
            )
            import json

            feature_manifest = json.loads(
                (base / "features.json").read_text(encoding="utf-8")
            )
            scaler_manifest = json.loads(
                (base / "scaler.json").read_text(encoding="utf-8")
            )
            report = validate_feature_dataset_v2(
                config=self.config,
                episode_payload=payload,
                feature_manifest=feature_manifest,
                scaler_manifest=scaler_manifest,
            )
            self.assertTrue(report["valid"], report["errors"])

    def test_selected_positive_header_verification_writes_pinned_manifests(self):
        payload = build_episode_plan_v2(
            config=self.config,
            target_events=(self.event,),
            record_loader=self.complete_loader,
        )
        pairs = parse_episode_pairs(payload["pairs"])
        verified_filing = __import__(
            "labflybain.events", fromlist=["FilingEvent"]
        ).FilingEvent(
            accepted_utc=pairs[0].positive_t0_utc,
            cik=pairs[0].cik,
            accession=pairs[0].positive_accessions[0],
            items=pairs[0].positive_items,
        )
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            fake_path = base / "filing.txt"
            fake_path.write_text("fixture", encoding="utf-8")
            source = SecSourceRecord(
                url="https://sec.test/filing.txt",
                local_path=str(fake_path),
                byte_size=fake_path.stat().st_size,
                sha256="abc123",
            )
            with patch(
                "labflybain.poc_pipeline_v2.verify_acceptance_headers",
                return_value=([verified_filing], [source]),
            ):
                result = verify_selected_positive_headers_v2(
                    pairs=pairs,
                    raw_root=base / "raw",
                    verification_manifest_path=base / "verify.json",
                    source_manifest_path=base / "sources.json",
                    client=object(),
                )
            self.assertEqual(result["verified_positive_count"], 1)
            self.assertTrue((base / "verify.json").exists())
            self.assertTrue((base / "sources.json").exists())

    def test_materialization_fits_scaler_on_development_and_writes_two_files(self):
        payload = build_episode_plan_v2(
            config=self.config,
            target_events=(self.event,),
            record_loader=self.complete_loader,
        )
        pairs = parse_episode_pairs(payload["pairs"])
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            result = materialize_episode_features_v2(
                config=self.config,
                pairs=pairs,
                record_loader=self.complete_loader,
                processed_root=base / "processed",
                scaler_manifest_path=base / "scaler.json",
                feature_manifest_path=base / "features.json",
            )
            self.assertEqual(result["pair_count"], 1)
            self.assertEqual(result["feature_file_count"], 2)
            self.assertTrue((base / "scaler.json").exists())
            self.assertTrue((base / "features.json").exists())
            files = list((base / "processed" / "development").rglob("*.csv.gz"))
            self.assertEqual(len(files), 2)


if __name__ == "__main__":
    unittest.main()
