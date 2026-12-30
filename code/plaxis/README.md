# PLAXIS 3D · Annular load preparation

[Python source](loads.py) · [Load schedule](loads.csv) · [Setup and tests](../)

This new example implements the pressure integration step from my circular plume loading workflow. All dimensions and pressures are synthetic.

Run `python loads.py` in this folder. The script converts a radial pressure profile into four uniform annular loads. It integrates the linear pressure between each pair of radii with the area weight 2πr, then divides the force by the ring area. This preserves the total downward force of **1,235.69 kN**. A simple average of endpoint pressures would give too little weight to the outer part of each ring.

The CSV lists inner and outer radii in metres, signed vertical traction in kPa (positive z upward) and downward force magnitude in kN. It is a schedule for assigning pressures to matching surfaces. This example stops before PLAXIS geometry creation and solver execution. No live PLAXIS session was used.
