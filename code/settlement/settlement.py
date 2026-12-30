"""Immediate settlement for a synthetic axisymmetric footing, SI units."""
from math import sqrt, isfinite

LAYERS = [(0.5, 12000), (1.5, 18000), (3, 28000), (4, 45000)]


def increments(layers=LAYERS, width=2, net=120, overburden=20, gradient=10):
    """Yield bottom depth (m) and settlement (mm) for each layer."""
    if not all(isfinite(x) and x > 0 for x in (width, net, overburden, gradient)):
        raise ValueError("Expected positive finite footing and stress inputs")
    peak_depth = width / 2
    peak = 0.5 + 0.1 * sqrt(net / (overburden + gradient * peak_depth))
    embedment = max(0.5, 1 - 0.5 * overburden / net)

    def influence(z):
        if z <= peak_depth:
            return 0.1 + (peak - 0.1) * z / peak_depth
        return peak * (2 * width - z) / (2 * width - peak_depth)

    top = 0
    for bottom, modulus in layers:
        if not (isfinite(bottom) and bottom > top and isfinite(modulus) and modulus > 0):
            raise ValueError("Check layer order and modulus")
        end = min(bottom, 2 * width)
        cuts = [top, end]
        if top < peak_depth < end:
            cuts.insert(1, peak_depth)
        area = sum((b - a) * (influence(a) + influence(b)) / 2
                   for a, b in zip(cuts, cuts[1:]))
        yield end, 1000 * embedment * net * area / modulus
        top = end
        if top == 2 * width:
            return
    raise ValueError("Profile must extend to twice the footing width")


if __name__ == "__main__":
    total = 0
    for depth, value in increments():
        total += value
        print(f"To {depth:.2f} m   layer {value:.3f} mm   cumulative {total:.3f} mm")
