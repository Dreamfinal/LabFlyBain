"""Ordering contract and failure-safe external-stage cleanup."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/a5_s60'))
from a5_s60_benchmark import cleanup_all, ordering
from labflybain.a5_v1.recipe import draw


class BenchmarkBrokerTests(unittest.TestCase):
    def test_order_uses_frozen_locked_draw_and_alternates_every_repetition(self):
        for family in (f'F{i:02}' for i in range(1, 14)):
            for run in range(64):
                first = 'Fly' if draw('locked', family, run, 'order', 0, 2) == 0 else 'Code'
                other = 'Code' if first == 'Fly' else 'Fly'
                for repetition in range(5):
                    self.assertEqual(ordering(family, run, repetition),
                                     [first, other] if repetition % 2 == 0 else [other, first])

    def test_failed_revoke_still_attempts_other_revokes_and_profile_close(self):
        called = []
        first = OSError('runtime revoke failed')
        second = OSError('destination revoke failed')

        def runtime():
            called.append('runtime')
            raise first

        def destination():
            called.append('destination')
            raise second

        def profile():
            called.append('profile')

        with self.assertRaises(OSError) as caught:
            cleanup_all([runtime, destination, profile])
        self.assertIs(caught.exception, first)
        self.assertEqual(called, ['runtime', 'destination', 'profile'])

    def test_successful_cleanup_attempts_every_owned_resource(self):
        called = []
        cleanup_all([lambda: called.append('stage'), lambda: called.append('profile')])
        self.assertEqual(called, ['stage', 'profile'])


if __name__ == '__main__':
    unittest.main()
