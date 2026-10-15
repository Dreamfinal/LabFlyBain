import tempfile
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

import lab002_synthetic_s20 as s20
from lab002_s70_locked import (
    LockedSecret,
    S70Invalid,
    build_material,
    derive_prng_master,
    generate_locked_material,
    public_generation_seal,
    seed_commitment,
)


class S70LockedProtocolTests(unittest.TestCase):
    def setUp(self):
        self.seed = bytes(range(32))
        self.salt = bytes(range(32, 64))

    def test_commitment_and_prng_master_vectors(self):
        a = LockedSecret("LAB002-D120-LOCKED-A", self.salt, self.seed)
        b = LockedSecret("LAB002-D120-LOCKED-B", self.salt, self.seed)
        self.assertEqual(
            "d2fb4b0fd2f9dafd0475c8ff1fb2fedb960c8fea74af0e7e891350658269abcc",
            seed_commitment(a),
        )
        self.assertEqual(
            "61664db1b3a879f5b0957c35582b28aec4fb6ca70b764a5fa0a682d9de7aa5e6",
            seed_commitment(b),
        )
        self.assertEqual(0x1445089DA831C8D5, derive_prng_master(a))
        self.assertEqual(0xFEBCBF951514D495, derive_prng_master(b))

    def test_secret_shape_fail_closed(self):
        with self.assertRaises(S70Invalid):
            LockedSecret("WRONG", self.salt, self.seed)
        with self.assertRaises(S70Invalid):
            LockedSecret("LAB002-D120-LOCKED-A", b"x" * 31, self.seed)
        with self.assertRaises(S70Invalid):
            LockedSecret("LAB002-D120-LOCKED-A", self.salt, b"x" * 31)

    def test_materialization_reproduces_canonical_dev_bytes(self):
        episodes = s20.generate_dev_split(s20.DEV_MASTER, "DEVELOPMENT")
        material = build_material(
            episodes, s20.DEV_MASTER, "DEVELOPMENT", provenance={}
        )
        self.assertEqual(
            "2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d",
            __import__("hashlib").sha256(material["visible_bytes"]).hexdigest(),
        )
        self.assertEqual(
            "09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32",
            __import__("hashlib").sha256(material["truth_bytes"]).hexdigest(),
        )

    def test_fake_locked_batch_generation_and_validation(self):
        secret = LockedSecret(
            "LAB002-D120-LOCKED-A", self.salt, self.seed
        )
        material = generate_locked_material(
            secret, provenance={"test_only": True}
        )
        self.assertEqual(448, material["quality"]["episode_count"])
        self.assertEqual(112, material["quality"]["pair_checks"])
        self.assertEqual(
            {"positive":112, "paired_decoy":112, "background_negative":224},
            material["quality"]["roles"],
        )
        self.assertLessEqual(
            material["quality"]["max_one_column_nuisance_balanced_accuracy"],
            0.55,
        )
        self.assertEqual(seed_commitment(secret), material["commitment"])
        self.assertNotEqual(s20.DEV_MASTER, material["master"])
        self.assertEqual(
            "LAB002-D120-LOCKED-A",
            material["visible_manifest"]["split_namespace"],
        )

    def test_public_generation_seal_contains_no_secret_or_master(self):
        fake = {
            "episodes":448,
            "rows":114688,
            "visible_bytes":123,
            "visible_sha256":"a"*64,
            "truth_bytes":456,
            "truth_sha256":"b"*64,
            "contestant_manifest_sha256":"c"*64,
            "evaluator_manifest_sha256":"d"*64,
            "quality":{"pair_checks":112},
        }
        seal = public_generation_seal(
            "LAB002-D120-LOCKED-A", "e"*64, fake
        )
        text = repr(seal).lower()
        self.assertNotIn("seed_hex", text)
        self.assertNotIn("salt_hex", text)
        self.assertNotIn("master", text)
        self.assertEqual("e"*64, seal["seed_commitment"])


if __name__ == "__main__":
    unittest.main()
