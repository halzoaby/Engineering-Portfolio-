# CAD · Tank foundation zoning

[Python generator](tank.py) · [Download editable DXF](tank.dxf) · [Setup and tests](../)

This new DXF example adapts the concentric zoning geometry from my tank foundation plotting workflow. The plan uses synthetic dimensions and contains no client drawings.

Run `python tank.py` here to regenerate the drawing in metres. Two 6 m radius tanks sit 14 m apart center to center, leaving a 2 m clear gap. Each footprint has boundaries at 45% and 80% of its radius. Change the arguments to `plan()` to explore different zone widths.

The drawing separates footprints, zone boundaries, axes and labels into four layers. The generator rejects overlapping or touching footprints and unordered zone ratios. The test reopens the DXF, checks units and circle count, and audits the drawing with ezdxf. This is a geometry example for discussion, without structural details or assigned spring constants.
