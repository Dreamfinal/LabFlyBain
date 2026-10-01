from __future__ import annotations

import math
import unittest
from datetime import datetime, timedelta, timezone

from labflybain.reference_v3 import (
    assert_reference_split_load_allowed,
    build_reference_bundle_v3,
    reference_unit_calendar_v3,
    validate_reference_bundle_v3,
)
from labflybain.stream_v3 import (
    FEATURE_NAMES_V3,
    StreamRecordV3,
    build_feature_ticks_v3,
    canonical_content_hash,
    dedupe_exact_stream,
    make_tick_range,
    model_entity_id,
    stream_records_from_hn_item,
)


UTC = timezone.utc


def make_record(
    *,
    at: datetime,
    source_class: str,
    record_id: str,
    origin: str,
    text: str,
    ticker: str = "GOOG",
) -> StreamRecordV3:
    return StreamRecordV3(
        first_observed_at_utc=at,
        source_class=source_class,
        source_record_id=record_id,
        entity_ticker=ticker,
        model_entity_id=model_entity_id(ticker),
        origin_id=origin,
        text_surface=text,
        url="",
        canonical_content_hash=canonical_content_hash(
            text,
            source_class=source_class,
            source_record_id=record_id,
        ),
        provenance_id=f"test:{record_id}",
    )


class StreamV3Tests(unittest.TestCase):
    def test_hn_item_reuses_guarded_surface_matcher(self):
        rows = stream_records_from_hn_item(
            {
                "item_id": 1,
                "first_observed_at_utc": "2026-10-02T00:00:01+00:00",
                "author_id": "alice",
                "title_first_seen": "Google launches a new service",
                "text_first_seen": "",
                "url_first_seen": "https://example.com/google-launch",
            }
        )
        self.assertEqual({row.entity_ticker for row in rows}, {"GOOG"})
        self.assertTrue(all(row.source_class == "community" for row in rows))

    def test_exact_content_dedup_keeps_earliest_causal_copy(self):
        t0 = datetime(2026, 10, 2, 0, 0, tzinfo=UTC)
        late = make_record(
            at=t0 + timedelta(minutes=15),
            source_class="community",
            record_id="hn:2",
            origin="hn:b",
            text="Google launches product",
        )
        early = make_record(
            at=t0,
            source_class="news",
            record_id="gdelt:1",
            origin="gdelt:a",
            text="Google launches product",
        )
        deduped = dedupe_exact_stream([late, early])
        self.assertEqual(len(deduped), 1)
        self.assertEqual(deduped[0].source_record_id, "gdelt:1")

    def test_feature_schema_has_twelve_frozen_features(self):
        self.assertEqual(len(FEATURE_NAMES_V3), 12)
        self.assertEqual(
            FEATURE_NAMES_V3[-3:],
            ("duplicate_ratio_60m", "novelty_ratio_60m", "silence_fraction_24h"),
        )

    def test_provenance_spread_survives_exact_content_dedup(self):
        t0 = datetime(2026, 10, 2, 0, 0, tzinfo=UTC)
        records = [
            make_record(
                at=t0,
                source_class="news",
                record_id="gdelt:1",
                origin="gdelt:source-a",
                text="Google launches product",
            ),
            make_record(
                at=t0 + timedelta(minutes=15),
                source_class="community",
                record_id="hn:2",
                origin="hn:user-b",
                text="Google launches product",
            ),
        ]
        ticks = (t0, t0 + timedelta(minutes=15))
        output = build_feature_ticks_v3(records, entity_ticker="GOOG", ticks=ticks)
        second = dict(zip(FEATURE_NAMES_V3, output[-1].values))
        self.assertAlmostEqual(second["log_mentions_60m"], math.log1p(1))
        self.assertAlmostEqual(second["log_unique_origins_60m"], math.log1p(2))
        self.assertEqual(second["cross_leg_count_60m"], 2.0)
        self.assertTrue(output[-1].active)

    def test_silence_fraction_uses_full_96_bin_provenance_window(self):
        t0 = datetime(2026, 10, 2, 0, 0, tzinfo=UTC)
        record = make_record(
            at=t0,
            source_class="news",
            record_id="gdelt:1",
            origin="gdelt:a",
            text="Google event",
        )
        output = build_feature_ticks_v3(
            [record],
            entity_ticker="GOOG",
            ticks=(t0,),
        )
        values = dict(zip(FEATURE_NAMES_V3, output[0].values))
        self.assertAlmostEqual(values["silence_fraction_24h"], 95 / 96)

    def test_tick_range_is_contiguous_15_minutes(self):
        start = datetime(2026, 10, 2, 0, 0, tzinfo=UTC)
        ticks = make_tick_range(start, start + timedelta(hours=1))
        self.assertEqual(len(ticks), 4)
        self.assertEqual(ticks[-1], start + timedelta(minutes=45))

    def test_reference_bundle_and_calendar_are_detector_independent(self):
        t0 = datetime(2026, 10, 2, 0, 0, tzinfo=UTC)
        record = make_record(
            at=t0 + timedelta(hours=1),
            source_class="news",
            record_id="gdelt:1",
            origin="gdelt:a",
            text="Google event",
        )
        bundle = build_reference_bundle_v3(
            [record],
            entity_ticker="GOOG",
            entity_day_utc=t0.date(),
        )
        self.assertTrue(validate_reference_bundle_v3(bundle)["valid"])
        self.assertEqual(len(bundle["evidence"]), 1)
        calendar = reference_unit_calendar_v3(
            t0_utc=t0,
            tickers=("GOOG",) * 10,
        )
        self.assertEqual(len(calendar), 280)
        with self.assertRaises(PermissionError):
            assert_reference_split_load_allowed(stage="tuning", split="holdout")


if __name__ == "__main__":
    unittest.main()
