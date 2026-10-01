from __future__ import annotations

import math
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.config import load_frozen_config_v2
from labflybain.poc_v2 import (
    FEATURE_NAMES,
    PocFeatureTick,
    PocNewsRecord,
    TargetCandidate,
    build_poc_feature_ticks,
    choose_negative_anchor,
    dedupe_exact,
    episode_source_ticks,
    episode_ticks,
    far_from_targets,
    fit_robust_scaler,
    gdelt_stamp_for_tick,
    is_observable_target,
    episode_has_activity,
    load_gdelt_poc_records,
    select_positive_candidates,
    source_manifest_complete,
    weekly_negative_candidates,
)
from labflybain.sec import qualifying_current_reports_from_records


UTC = timezone.utc


def dt(hour: int, minute: int = 0, *, day: int = 1) -> datetime:
    return datetime(2018, 1, day, hour, minute, tzinfo=UTC)


class PocV2Tests(unittest.TestCase):
    def test_config_v2_loader_does_not_replace_v1_loader(self):
        config = load_frozen_config_v2()
        self.assertEqual(config["protocol_version"], "2.0-poc")
        self.assertEqual(config["universe"]["issuer_count"], 10)

    def test_episode_ticks_are_global_15m_boundaries(self):
        ticks = episode_ticks(dt(10, 7))
        self.assertEqual(ticks[0], dt(8, 15))
        self.assertEqual(ticks[-1], dt(11, 30))
        self.assertTrue(
            all(right - left == timedelta(minutes=15) for left, right in zip(ticks, ticks[1:]))
        )


    def test_episode_source_ticks_add_eight_bin_feature_warmup(self):
        ticks = episode_source_ticks(dt(10, 0))
        self.assertEqual(ticks[0], dt(6, 0))
        self.assertEqual(ticks[-1], dt(11, 30))
        self.assertEqual(len(ticks), 23)

    def test_gdelt_stamp_requires_exact_15m_boundary(self):
        self.assertEqual(gdelt_stamp_for_tick(dt(10, 15)), "20180101101500")
        with self.assertRaises(ValueError):
            gdelt_stamp_for_tick(dt(10, 7))

    def test_gdelt_loader_uses_frozen_surface_matcher_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            stamp = "20180101000000"
            path = cache / f"{stamp}.gkg.csv.zip"
            rows = []
            for source, url, title in (
                ("publisher-a.com", "https://publisher-a.com/google-story", "Google launches product"),
                ("publisher-b.com", "https://publisher-b.com/unrelated", "Unrelated market story"),
            ):
                row = [""] * 27
                row[3] = source
                row[4] = url
                row[14] = ""
                row[26] = f"<PAGE_TITLE>{title}</PAGE_TITLE>"
                rows.append("\t".join(row))
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("fixture.gkg.csv", "\n".join(rows) + "\n")

            records, manifest = load_gdelt_poc_records(
                cache_dir=cache,
                ticker="GOOG",
                ticks=(dt(0, 0),),
            )
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0].source, "publisher-a.com")
            self.assertEqual(manifest[0]["status"], "available")
            self.assertIn("sha256", manifest[0])



    def test_gdelt_loader_parallel_transport_preserves_tick_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            ticks = tuple(dt(0, minute) for minute in (0, 15, 30, 45))
            calls = []

            def fake_fetch(cache_dir, stamp, *, timeout):
                calls.append(stamp)
                path = cache_dir / f"{stamp}.gkg.csv.zip"
                row = [""] * 27
                row[3] = "publisher.test"
                row[4] = f"https://publisher.test/google/{stamp}"
                row[26] = "<PAGE_TITLE>Google event</PAGE_TITLE>"
                with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                    archive.writestr("fixture.gkg.csv", "\t".join(row) + "\n")
                return path, "available"

            with patch("labflybain.poc_v2.fetch_gkg", side_effect=fake_fetch):
                records, manifest = load_gdelt_poc_records(
                    cache_dir=cache,
                    ticker="GOOG",
                    ticks=ticks,
                    fetch_missing=True,
                    download_workers=4,
                )

            self.assertEqual(set(calls), {gdelt_stamp_for_tick(tick) for tick in ticks})
            self.assertEqual(
                [item["stamp"] for item in manifest],
                [gdelt_stamp_for_tick(tick) for tick in ticks],
            )
            self.assertEqual(len(records), 4)

    def test_gdelt_loader_rejects_unsafe_worker_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                load_gdelt_poc_records(
                    cache_dir=Path(tmp),
                    ticker="GOOG",
                    ticks=(),
                    download_workers=0,
                )

    def test_observable_target_uses_frozen_presence_window(self):
        target = dt(12, 0)
        records = [
            PocNewsRecord(target - timedelta(minutes=61), "too-early", "A"),
            PocNewsRecord(target + timedelta(minutes=120), "edge", "B"),
        ]
        self.assertTrue(is_observable_target(records, t0_utc=target))
        self.assertFalse(
            is_observable_target(records[:1], t0_utc=target)
        )

    def test_episode_activity_ignores_feature_warmup_only_records(self):
        emitted = episode_ticks(dt(10, 0))
        records = [
            PocNewsRecord(emitted[0] - timedelta(minutes=15), "warmup", "A")
        ]
        self.assertFalse(episode_has_activity(records, emitted_ticks=emitted))
        records.append(PocNewsRecord(emitted[0], "active", "B"))
        self.assertTrue(episode_has_activity(records, emitted_ticks=emitted))

    def test_source_manifest_complete_requires_all_bins_available(self):
        self.assertTrue(
            source_manifest_complete(
                [{"status": "available"}, {"status": "available"}]
            )
        )
        self.assertFalse(
            source_manifest_complete(
                [{"status": "available"}, {"status": "not_cached"}]
            )
        )

    def test_weekly_negative_candidates_are_split_bounded_and_deterministic(self):
        positive = datetime(2018, 7, 2, 10, 7, tzinfo=UTC)
        kwargs = dict(
            positive_anchor_utc=positive,
            cik="0001",
            split_start_utc=datetime(2018, 1, 1, tzinfo=UTC),
            split_end_exclusive_utc=datetime(2019, 1, 1, tzinfo=UTC),
            weeks_max=4,
        )
        first = weekly_negative_candidates(**kwargs)
        second = weekly_negative_candidates(**kwargs)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 8)
        self.assertTrue(all(item.weekday() == positive.weekday() for item in first))
        self.assertTrue(all(item.minute == 0 for item in first))
        self.assertTrue(all(datetime(2018, 1, 1, tzinfo=UTC) <= item < datetime(2019, 1, 1, tzinfo=UTC) for item in first))

    def test_positive_selection_is_hash_deterministic(self):
        candidates = [
            TargetCandidate(dt(12, day=3), "0001", "A"),
            TargetCandidate(dt(12, day=2), "0001", "B"),
            TargetCandidate(dt(12, day=4), "0001", "C"),
        ]
        forward = select_positive_candidates(candidates, split="development", limit=2)
        reverse = select_positive_candidates(reversed(candidates), split="development", limit=2)
        self.assertEqual(forward, reverse)
        self.assertEqual(len(forward), 2)

    def test_negative_selection_prefers_weekday_and_four_hour_bucket(self):
        positive = datetime(2018, 1, 8, 10, 0, tzinfo=UTC)  # Monday, bucket 2.
        candidates = [
            datetime(2018, 1, 9, 10, 0, tzinfo=UTC),
            datetime(2018, 1, 15, 11, 0, tzinfo=UTC),  # matching Monday + bucket.
            datetime(2018, 1, 22, 18, 0, tzinfo=UTC),
        ]
        chosen = choose_negative_anchor(
            candidates,
            cik="0001",
            positive_anchor_utc=positive,
        )
        self.assertEqual(chosen, candidates[1])

    def test_far_from_targets_uses_frozen_24h_boundary(self):
        anchor = dt(12, day=3)
        self.assertTrue(
            far_from_targets(anchor, [anchor - timedelta(hours=24)], minimum_hours=24)
        )
        self.assertFalse(
            far_from_targets(anchor, [anchor - timedelta(hours=23, minutes=59)], minimum_hours=24)
        )

    def test_exact_dedupe_keeps_earliest_copy(self):
        records = [
            PocNewsRecord(dt(0, 15), "same", "B"),
            PocNewsRecord(dt(0, 0), "same", "A"),
            PocNewsRecord(dt(0, 15), "other", "C"),
        ]
        deduped = dedupe_exact(records)
        self.assertEqual(len(deduped), 2)
        self.assertEqual(deduped[0].record_id, "same")
        self.assertEqual(deduped[0].timestamp_utc, dt(0, 0))

    def test_feature_builder_uses_six_features_and_is_causal(self):
        ticks = tuple(dt(0, minute) for minute in (0, 15, 30, 45))
        records = [
            PocNewsRecord(dt(0, 0), "r0", "A"),
            PocNewsRecord(dt(0, 15), "r1", "B"),
            PocNewsRecord(dt(0, 30), "r2", "A"),
            PocNewsRecord(dt(0, 45), "r3", "C"),
            PocNewsRecord(dt(1, 0), "future", "Z"),
        ]
        built = build_poc_feature_ticks(records, entity_id="E1", ticks=ticks)
        self.assertEqual(len(built), 4)
        self.assertTrue(all(len(item.values) == len(FEATURE_NAMES) == 6 for item in built))

        first = built[0].values
        self.assertAlmostEqual(first[0], math.log1p(1))
        self.assertAlmostEqual(first[1], math.log1p(1))
        self.assertAlmostEqual(first[2], math.log1p(1))
        self.assertAlmostEqual(first[4], math.log1p(1))

        last = built[-1].values
        self.assertAlmostEqual(last[1], math.log1p(4))
        self.assertAlmostEqual(last[4], math.log1p(3))

        without_future = build_poc_feature_ticks(records[:-1], entity_id="E1", ticks=ticks)
        self.assertEqual(built, without_future)

    def test_robust_scaler_uses_frozen_floor_and_clip(self):
        ticks = [
            PocFeatureTick("E", dt(0), (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)),
            PocFeatureTick("E", dt(0, 15), (1.0, 1.0, 1.0, 1.0, 1.0, 1.0)),
            PocFeatureTick("E", dt(0, 30), (2.0, 2.0, 2.0, 2.0, 2.0, 2.0)),
        ]
        scaler = fit_robust_scaler(ticks)
        self.assertEqual(scaler.medians, (1.0,) * 6)
        transformed = scaler.transform((100.0,) * 6)
        self.assertEqual(transformed, (8.0,) * 6)

    def test_sec_poc_helper_supports_8k_and_baba_6k_without_amendments(self):
        records = [
            {
                "form": "8-K",
                "items": "2.02",
                "acceptanceDateTime": "2018-01-02T12:00:00Z",
                "accessionNumber": "a",
            },
            {
                "form": "8-K",
                "items": "8.01",
                "acceptanceDateTime": "2018-01-02T13:00:00Z",
                "accessionNumber": "b",
            },
            {
                "form": "6-K",
                "items": "",
                "acceptanceDateTime": "2018-01-03T12:00:00Z",
                "accessionNumber": "c",
            },
            {
                "form": "6-K/A",
                "items": "",
                "acceptanceDateTime": "2018-01-04T12:00:00Z",
                "accessionNumber": "d",
            },
        ]
        domestic = qualifying_current_reports_from_records(
            "1",
            records,
            target_form="8-K",
            qualifying_8k_items={"2.02"},
            start_utc=datetime(2018, 1, 1, tzinfo=UTC),
            end_utc=datetime(2019, 1, 1, tzinfo=UTC),
        )
        foreign = qualifying_current_reports_from_records(
            "1577552",
            records,
            target_form="6-K",
            qualifying_8k_items={"2.02"},
            start_utc=datetime(2018, 1, 1, tzinfo=UTC),
            end_utc=datetime(2019, 1, 1, tzinfo=UTC),
        )
        self.assertEqual([item.accession for item in domestic], ["a"])
        self.assertEqual([item.accession for item in foreign], ["c"])
        self.assertEqual(foreign[0].items, ())


if __name__ == "__main__":
    unittest.main()
