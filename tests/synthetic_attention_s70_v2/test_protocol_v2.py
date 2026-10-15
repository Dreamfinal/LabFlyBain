import hashlib
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"src"
sys.path.insert(0,str(SRC))

import lab002_synthetic_isolation as isolation
from lab002_s70_v2 import (
    BATCH_IDS,
    PROTOCOL_ID,
    RSS_LIMIT_BYTES,
    V1_CPU_LIMIT_SECONDS,
    V2_CPU_LIMIT_SECONDS,
    V2LockedSecret,
    V2SharedRunnerPool,
    _relabel_material_protocol_v2,
    derive_prng_master,
    generate_locked_material,
    seed_commitment,
    v2_public_generation_seal,
)


class ProtocolV2Tests(unittest.TestCase):
    def setUp(self):
        self.seed=bytes(range(32))
        self.salt=bytes(range(32,64))

    def test_domains_vectors_and_batch_ids(self):
        self.assertEqual(("LAB002-V2-LOCKED-A","LAB002-V2-LOCKED-B"),BATCH_IDS)
        a=V2LockedSecret(BATCH_IDS[0],self.salt,self.seed)
        b=V2LockedSecret(BATCH_IDS[1],self.salt,self.seed)
        self.assertEqual(
            "c360c86ec4b18a938f287890e620ed35c54580a20ce0bdc4b59e102d16db48a5",
            seed_commitment(a),
        )
        self.assertEqual(
            "db41416d48b4c3a80c6b368329f5b3934af318094775f81317147a4da38ec0be",
            seed_commitment(b),
        )
        self.assertEqual(0x87CD362EE5BA4847,derive_prng_master(a))
        self.assertEqual(0x848E7E024AB2CC14,derive_prng_master(b))
        self.assertEqual("LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2",PROTOCOL_ID)

    def test_dummy_v2_generation_full_448(self):
        secret=V2LockedSecret(BATCH_IDS[0],self.salt,self.seed)
        material=generate_locked_material(secret,provenance={"test_only":True})
        self.assertEqual(448,material["quality"]["episode_count"])
        self.assertEqual(112,material["quality"]["pair_checks"])
        self.assertEqual(114688,material["quality"]["schema_rows"])
        self.assertEqual(0.5,material["quality"]["max_one_column_nuisance_balanced_accuracy"])
        self.assertEqual(BATCH_IDS[0],material["visible_manifest"]["split_namespace"])
        self.assertEqual(PROTOCOL_ID,material["visible_manifest"]["protocol_id"])
        self.assertEqual(PROTOCOL_ID,material["truth_manifest"]["protocol_id"])
        self.assertEqual(seed_commitment(secret),material["commitment"])

    def test_manifest_relabel_is_metadata_only(self):
        visible_bytes=b"visible-bytes"
        truth_bytes=b"truth-bytes"
        base={
            "visible_bytes":visible_bytes,
            "truth_bytes":truth_bytes,
            "visible_manifest":{"protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1","x":1},
            "truth_manifest":{"protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1","y":2},
            "other":{"z":3},
        }
        out=_relabel_material_protocol_v2(base)
        self.assertIs(visible_bytes,out["visible_bytes"])
        self.assertIs(truth_bytes,out["truth_bytes"])
        self.assertEqual(PROTOCOL_ID,out["visible_manifest"]["protocol_id"])
        self.assertEqual(PROTOCOL_ID,out["truth_manifest"]["protocol_id"])
        self.assertEqual({"x":1},{k:v for k,v in out["visible_manifest"].items() if k!="protocol_id"})
        self.assertEqual({"y":2},{k:v for k,v in out["truth_manifest"].items() if k!="protocol_id"})
        self.assertEqual(base["other"],out["other"])
        self.assertEqual("LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",base["visible_manifest"]["protocol_id"])
        self.assertEqual("LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",base["truth_manifest"]["protocol_id"])

    def test_public_seal_has_v2_protocol_and_no_master_secret(self):
        fake={
            "episodes":448,"rows":114688,
            "visible_bytes":1,"visible_sha256":"a"*64,
            "truth_bytes":2,"truth_sha256":"b"*64,
            "contestant_manifest_sha256":"c"*64,
            "evaluator_manifest_sha256":"d"*64,
            "quality":{"pair_checks":112},
        }
        seal=v2_public_generation_seal(BATCH_IDS[0],"e"*64,fake)
        self.assertEqual(PROTOCOL_ID,seal["protocol_id"])
        text=repr(seal).lower()
        self.assertNotIn("seed_hex",text)
        self.assertNotIn("salt_hex",text)
        self.assertNotIn("master",text)

    def test_v2_limit_constants_are_minimal_change(self):
        self.assertEqual(600.0,V2_CPU_LIMIT_SECONDS)
        self.assertEqual(0.100,V1_CPU_LIMIT_SECONDS)
        self.assertEqual(64*1024*1024,RSS_LIMIT_BYTES)
        self.assertEqual(0.100,isolation.CPU_LIMIT_SECONDS)

    def test_v2_runner_scopes_and_restores_cpu_limit(self):
        self.assertEqual(0.100,isolation.CPU_LIMIT_SECONDS)
        with V2SharedRunnerPool() as runner:
            self.assertEqual(600.0,isolation.CPU_LIMIT_SECONDS)
            summary=runner.isolation_summary
            self.assertEqual(600.0,summary["child_cpu_hard_ceiling_seconds"])
            self.assertEqual(64*1024*1024,summary["child_peak_rss_hard_ceiling_bytes"])
            self.assertEqual(10.0,summary["tick_watchdog_seconds"])
        self.assertEqual(0.100,isolation.CPU_LIMIT_SECONDS)


if __name__=="__main__":
    unittest.main()
