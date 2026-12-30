"""Offline checks only. Test doubles do not exercise Bentley software."""
import csv
import math
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import Mock, patch

from plaxis.analysis import build, calculate, settlements, export, patches
from plaxis.loads import rings


class Workflow(unittest.TestCase):
    def test_polygon_force(self):
        for n in (8, 24, 48):
            cells = list(patches(n))
            for i, (_, _, _, expected) in enumerate(rings()):
                force = 0
                for vertices, pressure in cells[i*n:(i+1)*n]:
                    area = sum(a[0]*b[1] - b[0]*a[1] for a, b in
                               zip(vertices, vertices[1:] + vertices[:1])) / 2
                    self.assertGreater(area, 0)
                    force -= area * pressure
                self.assertAlmostEqual(force, expected)

    def test_model_sequence(self):
        model = Mock(Soillayers=[object()], SurfaceLoads=[])
        model.surfaceload.side_effect = lambda *args: model.SurfaceLoads.append(Obj())
        phase = model.phase.return_value

        def stage():
            for load in model.SurfaceLoads:
                load.sigz = {phase: load.sigz}
        model.gotostages.side_effect = stage
        phases = build(model, 24, 0.07)
        self.assertEqual(len(model.SurfaceLoads), 96)
        model.mesh.assert_called_once_with(0.07)
        model.activate.assert_called_once_with(model.SurfaceLoads, phase)
        model.deactivate.assert_called_once_with(model.SurfaceLoads, phases[0])
        for item in phases:
            item.CalculationResult.value = 1
        model.view.return_value = 12001
        self.assertEqual(calculate(model, phases), 12001)
        model.calculate.assert_called_once()
        model.view.assert_called_once_with(phase)

    def test_failure_blocks_output(self):
        model, phase = Mock(), Mock()
        phase.CalculationResult.value = 2
        with self.assertRaises(RuntimeError):
            calculate(model, [phase])
        model.view.assert_not_called()

    def output(self, uz):
        fields = Obj(X="x", Y="y", Z="z", Uz="uz")
        data = dict(x=[3, 0, 0], y=[4, 0, 0], z=[0, -1, 0], uz=uz)
        return Obj(Phases=[None, Obj(Identification=Obj(value="Radial load"))],
                   ResultTypes=Obj(Soil=fields),
                   getresults=lambda phase, field, mode: data[field])

    def test_sign_radius_and_export(self):
        rows = settlements(self.output([0.001, -0.01, -0.002]))
        self.assertEqual([row[-1] for row in rows], [2, -1])
        self.assertEqual(rows[1][3], 5)
        with tempfile.TemporaryDirectory() as folder:
            with patch("builtins.print"):
                export(rows, Path(folder))
            with (Path(folder) / "settlement.csv").open() as f:
                self.assertEqual(len(list(csv.DictReader(f))), 2)

    def test_bad_data(self):
        for values in ([0], [1, 2, math.nan]):
            with self.assertRaises(ValueError):
                settlements(self.output(values))
