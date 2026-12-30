# PFAS transport · One-dimensional column flushing

[Python source](transport.py) · [Setup and tests](../)

This adaptation of my column model uses a synthetic, initially equilibrated column and clean inflow. The finite-volume solver tracks advection, dispersion, equilibrium uptake, slower exchange and mixing in initially clean outlet tubing. Distance is scaled by column length and time by the time to flush one pore volume (PV).

Run `python transport.py` here. Compare two cases at the same total sorption capacity. One makes all sites respond instantly. The other assigns 40% to equilibrium and 60% to slower exchange. Both use 60 cells, a dimensionless dispersion coefficient of 0.01 and 0.08 PV of tubing. The slow exchange rate is 0.6 per PV.

The two-site curve declines earlier and retains a longer tail. After 15 PV, **99.73%** of initial mass has left the two-site system. The mass check adds dissolved, sorbed, tubing and exported mass at every output time. This idealized example has no compound-specific calibration or field measurements.
