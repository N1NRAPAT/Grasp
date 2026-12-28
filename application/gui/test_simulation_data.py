import json
import math
import tempfile
import unittest
from pathlib import Path

from simulation_data import generate, load, FIXTURE, AXES


class TelemetryTest(unittest.TestCase):
    def test_fixture_matches_seeded_generator(self):
        self.assertEqual(load(), generate())
        self.assertEqual(len(load()['samples']), 181)

    def test_rotational_consistency(self):
        samples = load()['samples']
        for previous, row in zip(samples, samples[1:]):
            for axis in AXES:
                a, b = previous['mechanics'][axis], row['mechanics'][axis]
                dt = row['elapsed_s'] - previous['elapsed_s']
                expected = math.degrees((a['angular_velocity_rad_s'] + b['angular_velocity_rad_s']) / 2 * dt)
                actual = (b['angle_deg'] - a['angle_deg']) % 360
                self.assertAlmostEqual(actual, expected, places=3)

    def test_reject_invalid_data(self):
        data = generate()
        data['samples'][0]['environment']['relative_humidity_pct'] = 105
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'invalid.json'
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                load(path)

    def test_reject_non_synthetic(self):
        data = generate()
        data['synthetic'] = False
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'invalid.json'
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                load(path)


if __name__ == '__main__':
    unittest.main()
