"""Convert a piecewise linear pressure profile to annular PLAXIS load inputs."""
import csv
from math import pi, isfinite

PROFILE = [(0, 100), (1, 80), (2, 35), (3, 10), (4, 0)]


def rings(profile=PROFILE):
    """Input pairs are radius (m) and downward pressure magnitude (kPa)."""
    if len(profile) < 2 or profile[0][0] != 0:
        raise ValueError("Profile must start at the center and span a radius")
    for (a, p), (b, q) in zip(profile, profile[1:]):
        if not all(map(isfinite, (a, b, p, q))) or b <= a or min(p, q) < 0:
            raise ValueError("Check radii and pressure magnitudes")
        # Exact integral of 2*pi*r*p(r) on a linear segment.
        force = pi * (b - a) * ((2*a + b)*p + (a + 2*b)*q) / 3
        yield a, b, -force / (pi * (b*b - a*a)), force


if __name__ == "__main__":
    rows = list(rings())
    with open("loads.csv", "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["inner_m", "outer_m", "qz_kPa", "downward_kN"])
        writer.writerows(rows)
    print(f"Total downward force {sum(row[-1] for row in rows):.2f} kN")
