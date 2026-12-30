# Layered footing settlement

[Python source](settlement.py) · [Setup and tests](../)

This Python adaptation isolates the immediate settlement calculation from my modified Schmertmann spreadsheet workflow. The synthetic circular footing has a 2 m diameter, 120 kPa net pressure, 20 kPa initial effective overburden and a 10 kPa/m effective stress gradient.

Run `python settlement.py` here to see each layer’s contribution. The script integrates a piecewise linear strain influence diagram from the footing base to two diameters below it, splitting any layer that crosses the peak at half a diameter. Each area is divided by the layer modulus and scaled by net pressure and the embedment correction. The time factor is one.

| Depth below base (m) | Modulus (MPa) | Settlement (mm) |
|---|---:|---:|
| 0–0.5 | 12 | 1.146 |
| 0.5–1.5 | 18 | 3.641 |
| 1.5–3 | 28 | 2.406 |
| 3–4 | 45 | 0.285 |

The 0.5–1.5 m layer spans the peak and accounts for nearly half of the **7.478 mm** total. This example excludes consolidation and ground improvement design.
