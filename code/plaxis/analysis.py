"""Synthetic PLAXIS 3D example. Live execution requires a dedicated Input session."""
import argparse
import csv
from getpass import getpass
from math import cos, sin, pi, hypot, isfinite
from pathlib import Path

if __package__:
    from .loads import rings
else:
    from loads import rings


def patches(sectors=24):
    """Tile each annulus with non-overlapping polygons preserving ring force."""
    if sectors < 8 or sectors % 4:
        raise ValueError("Use a multiple of four sectors, at least eight")
    step = 2 * pi / sectors
    directions = [(cos(i * step), sin(i * step)) for i in range(sectors)]

    def point(r, i):
        x, y = directions[i % sectors]
        return (r * x, r * y, 0.0)

    for a, b, qz, _ in rings():
        for i in range(sectors):
            vertices = [point(a, i), point(b, i), point(b, i+1)]
            if a:
                vertices.append(point(a, i+1))
            yield vertices, qz * step / sin(step)


def build(g, sectors, mesh):
    g.setproperties("Title", "Synthetic radial loading", "UnitLength", "m",
                    "UnitForce", "kN", "UnitTime", "day")
    g.SoilContour.initializerectangular(-20, -20, 20, 20)
    hole = g.borehole(0, 0)
    g.soillayer(20)
    hole.Head = -20
    soil = g.soilmat()
    soil.setproperties("Identification", "Elastic example", "SoilModel", 1,
                       "gammaUnsat", 18, "gammaSat", 20, "nu", 0.3,
                       "Gref", 30000 / 2.6)
    g.setmaterial(g.Soillayers[0], soil)
    g.gotostructures()
    create_load = getattr(g, "surfaceload", None) or g.surfload
    pressures = []
    for points, pressure in patches(sectors):
        create_load(*points)
        g.SurfaceLoads[-1].sigz = pressure
        pressures.append(pressure)
    g.gotomesh()
    g.mesh(mesh)
    g.gotostages()
    initial = g.InitialPhase
    g.deactivate(g.SurfaceLoads, initial)
    phase = g.phase(initial)
    phase.Identification = "Radial load"
    phase.Deform.ResetDisplacementsToZero = True
    g.activate(g.SurfaceLoads, phase)
    # Each patch should remain a single surface after intersection.
    actual = sorted(float(load.sigz[phase]) for load in g.SurfaceLoads[:])
    if len(actual) != len(pressures) or any(
            abs(x-y) > 1e-5 for x, y in zip(actual, sorted(pressures))):
        raise RuntimeError("Check staged surface subdivision and pressures")
    return initial, phase


def calculate(g, phases):
    g.calculate()
    for phase in phases:
        status = phase.CalculationResult.value
        if str(status) not in {"1", "OK", "OK (1)"}:
            raise RuntimeError(f"Calculation failed for {phase.Identification.value} "
                               f"({status}, log {phase.LogInfo.value})")
    return g.view(phases[-1])


def settlements(output):
    """Return surface node coordinates, radius, Uz in m and downward motion in mm."""
    phases = output.Phases[:]
    if len(phases) != 2 or phases[-1].Identification.value != "Radial load":
        raise RuntimeError("Unexpected Output project or phase")
    soil = output.ResultTypes.Soil
    columns = [list(output.getresults(phases[-1], field, "node"))
               for field in (soil.X, soil.Y, soil.Z, soil.Uz)]
    if len(set(map(len, columns))) != 1:
        raise ValueError("Mismatched result lengths")
    rows = []
    for x, y, z, uz in zip(*columns):
        if not all(map(isfinite, (x, y, z, uz))):
            raise ValueError("Nonfinite nodal data")
        if abs(z) <= 1e-6:
            rows.append((x, y, z, hypot(x, y), uz, -1000 * uz))
    if not rows or min(r[3] for r in rows) > 1e-6:
        raise ValueError("Missing ground surface or center node")
    return sorted(rows, key=lambda row: row[3])


def export(rows, folder):
    peak = max(rows, key=lambda row: row[-1])
    with (folder / "settlement.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x_m", "y_m", "z_m", "radius_m", "uz_m", "settlement_mm"])
        writer.writerows(rows)
    print(f"Center {rows[0][-1]:.4f} mm | maximum {peak[-1]:.4f} mm "
          f"at ({peak[0]:.3f}, {peak[1]:.3f}) m")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--new-project", type=Path, metavar="NEW_FOLDER",
                        help="Replace the current dedicated Input session with a new project")
    parser.add_argument("--port", type=int, default=10000)
    parser.add_argument("--sectors", type=int, default=24)
    parser.add_argument("--mesh", type=float, default=0.07)
    args = parser.parse_args()
    geometry = list(patches(args.sectors))
    if not 0 < args.mesh <= 1:
        parser.error("Mesh factor must be in (0, 1]")
    print(f"{len(geometry)} patches | {sum(r[3] for r in rings()):.2f} kN downward")
    if args.new_project is None:
        print("Geometry check only. No PLAXIS connection or solver results.")
        return
    from plxscripting.easy import new_server
    folder = args.new_project.resolve()
    if folder.exists():
        parser.error("Choose an unused run folder")
    password = getpass("Local PLAXIS scripting password: ")
    server, model = new_server("localhost", args.port, password=password)
    if input("This replaces the active Input project. Type NEW to proceed: ") != "NEW":
        return
    folder.mkdir(parents=True)
    if not server.new():
        raise RuntimeError("Input did not confirm a new project")
    phases = build(model, args.sectors, args.mesh)
    model.save(str(folder / "radial.p3d"))
    output_port = calculate(model, phases)
    model.save()
    _, output = new_server("localhost", output_port, password=password)
    export(settlements(output), folder)


if __name__ == "__main__":
    main()
