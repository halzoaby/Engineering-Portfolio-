import math
import unittest
from io import StringIO

import ezdxf
import numpy as np

from cad.tank import plan
from pfas.transport import flush
from plaxis.loads import rings
from settlement.settlement import increments


class EngineeringTests(unittest.TestCase):
    def test_pressure_cone(self):
        rows = list(rings([(0, 90), (1, 60), (3, 0)]))
        self.assertAlmostEqual(sum(r[3] for r in rows), math.pi * 9 * 90 / 3)
        for a, b, qz, force in rows:
            self.assertAlmostEqual(-qz * math.pi * (b*b - a*a), force)

    def test_bad_radii(self):
        with self.assertRaises(ValueError):
            list(rings([(0, 1), (0, 2)]))

    def test_uniform_soil(self):
        # Area of the trapezoid + triangle = 0.4 + 1.05 m.
        result = list(increments([(4, 20000)]))
        self.assertAlmostEqual(result[0][1], 110 * 1.45 / 20)

    def test_short_profile(self):
        with self.assertRaises(ValueError):
            list(increments([(1, 10000)]))

    def test_mass(self):
        for fast in (0.4, 1):
            _, outlet, exported, error = flush(fast=fast)
            self.assertLess(abs(error).max(), 1e-7)
            self.assertGreaterEqual(outlet.min(), -1e-8)
            self.assertTrue(np.all(np.diff(exported) >= -1e-8))

    def test_no_sorption(self):
        _, _, exported, _ = flush(capacity=0)
        self.assertAlmostEqual(exported[-1], 1, places=6)

    def test_dxf_roundtrip(self):
        stream = StringIO()
        plan().write(stream)
        stream.seek(0)
        doc = ezdxf.read(stream)
        self.assertEqual(doc.units, ezdxf.units.M)
        self.assertFalse(doc.audit().has_errors)
        self.assertEqual(len(doc.modelspace().query("CIRCLE")), 6)

    def test_overlap(self):
        with self.assertRaises(ValueError):
            plan(radius=8)
