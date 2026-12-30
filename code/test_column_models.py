import unittest
import numpy as np
from column_models import breakthrough, release, fit, synthetic_tests


class ColumnTests(unittest.TestCase):
    def test_midpoint(self):
        self.assertEqual(breakthrough(3, 3, 2), 0.5)

    def test_release_limits(self):
        values = release([0, 1, 1000], 1, 1, 1, 0.2, 1, 0.1)
        self.assertEqual(values[0], 0)
        self.assertGreater(values[1], 0)
        self.assertLess(values[2], 1e-8)

    def test_recovery(self):
        pv, y, z = synthetic_tests()
        logistic, transient = fit(pv, y, z)
        self.assertAlmostEqual(logistic[0], 4, delta=0.1)
        for data, predicted in [(y, breakthrough(pv, *logistic)),
                                (z, release(pv, *transient))]:
            self.assertLess(np.sqrt(np.mean((data - predicted)**2)), 0.025)
