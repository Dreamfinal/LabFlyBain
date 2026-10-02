import copy
import json
import unittest

from labflybain.code_v4 import CodeV4, _source


def record(n, stamp, title, source="one.example", url="https://one.example/"):
    return {"record_id": f"{n:064x}", "observed_at_utc": stamp, "title": title, "source": source, "url": url, "text": None}


def chunk(stamp, records=(), final=True):
    return {"tick_id": stamp, "observed_at_utc": stamp, "final_chunk": final, "records": list(records)}


class CodeTests(unittest.TestCase):
    def test_watch_then_signal_and_stable_first_date(self):
        engine = CodeV4()
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        first = engine.process_tick(chunk(a, [record(1, a, "Intel chip expansion plan")]))["discoveries"][0]
        second = engine.process_tick(chunk(b, [record(2, b, "Intel chip expansion plan", "two.example"), record(3, b, "Intel chip expansion plans", "three.example")]))["discoveries"][0]
        self.assertEqual((first["state"], second["state"]), ("WATCH", "SIGNAL"))
        self.assertEqual(second["first_detected_at_utc"], a)
        self.assertEqual(second["evidence_record_ids"], [f"{1:064x}", f"{3:064x}"])
        self.assertEqual(second["discovery_id"], first["discovery_id"])

    def test_source_normalization_and_empty_source(self):
        self.assertEqual(_source("HTTPS://WWW.Example.com./a"), "example.com")
        self.assertEqual(_source(""), "")
        self.assertEqual(_source("www.bücher.example"), "xn--bcher-kva.example")
        a = "2024-01-01T00:00:00Z"
        self.assertEqual(CodeV4().process_tick(chunk(a, [record(1, a, "chip expansion", "")]))["discoveries"], [])

    def test_nonfinal_chunks_and_empty_bins(self):
        a, b, c, d, e = [f"2024-01-01T01:{m:02d}:00Z" for m in (0, 10, 20, 30, 40)]
        engine = CodeV4()
        self.assertEqual(engine.process_tick(chunk(a, [record(1, a, "chip expansion")], False))["discoveries"], [])
        self.assertEqual(len(engine.process_tick(chunk(a))["discoveries"]), 1)
        for stamp in (b, c, d, e):
            self.assertEqual(engine.process_tick(chunk(stamp))["discoveries"], [])
        self.assertEqual(engine._clusters[0].n_history, [1, 1, 1, 1, 0])

    def test_empty_tokens_never_merge_or_emit(self):
        a = "2024-01-01T00:00:00Z"
        engine = CodeV4()
        output = engine.process_tick(chunk(a, [record(1, a, "a and the"), record(2, a, "a and the")]))
        self.assertEqual(output["discoveries"], [])
        self.assertEqual(len(engine._clusters), 2)

    def test_reject_future_duplicate_and_impossible_date(self):
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine = CodeV4()
        with self.assertRaisesRegex(ValueError, "future_record"):
            engine.process_tick(chunk(a, [record(1, b, "chip expansion")]))
        engine.process_tick(chunk(a, [record(1, a, "chip expansion")]))
        with self.assertRaisesRegex(ValueError, "duplicate_record_id"):
            engine.process_tick(chunk(b, [record(1, b, "chip expansion")]))
        with self.assertRaises(ValueError):
            CodeV4().process_tick(chunk("2024-02-30T00:00:00Z"))

    def test_cap_does_not_backdate_unemitted_ids(self):
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine = CodeV4()
        titles = ["uniqueterm" + chr(97 + n // 26) + chr(97 + n % 26) for n in range(40)]
        first = engine.process_tick(chunk(a, [record(n + 1, a, title) for n, title in enumerate(titles)]))
        self.assertEqual(len(first["discoveries"]), 32)
        snapshot = copy.deepcopy(first)
        second = engine.process_tick(chunk(b, [record(n + 101, b, title, "two.example") for n, title in enumerate(titles)]))
        self.assertEqual(len(second["discoveries"]), 8)
        self.assertTrue(all(item["first_detected_at_utc"] == b for item in second["discoveries"]))
        self.assertEqual(first, snapshot)
        self.assertLessEqual(len(json.dumps(first["discoveries"], separators=(",", ":")).encode()), 32000)


if __name__ == "__main__":
    unittest.main()
