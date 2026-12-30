"""Generate an editable plan of two synthetic tank foundations in metres."""
from math import isfinite
import ezdxf
from ezdxf import units

CENTERS = (-7, 7)


def plan(radius=6, inner=0.45, outer=0.8):
    if not (isfinite(radius) and 0 < radius < 7 and 0 < inner < outer < 1):
        raise ValueError("Check tank clearance and zone ratios")
    doc = ezdxf.new("R2010", units=units.M)
    model = doc.modelspace()
    for layer, color in [("FOOTPRINT", 5), ("ZONES", 3), ("AXES", 8), ("LABELS", 7)]:
        doc.layers.add(layer, color=color)
    for i, x in enumerate(CENTERS, 1):
        for scale in (inner, outer, 1):
            layer = "FOOTPRINT" if scale == 1 else "ZONES"
            model.add_circle((x, 0), radius * scale, dxfattribs={"layer": layer})
        model.add_line((x, -radius), (x, radius), dxfattribs={"layer": "AXES"})
        model.add_text(f"T{i}  R={radius:g} m", height=0.45,
                       dxfattribs={"layer": "LABELS"}).set_placement((x-1.6, -radius-1))
    return doc


if __name__ == "__main__":
    plan().saveas("tank.dxf")
