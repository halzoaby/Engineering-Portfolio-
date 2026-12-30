# PLAXIS 3D · From radial pressure to surface settlement

[Analysis runner](analysis.py) · [Pressure integration](loads.py) · [Load schedule](loads.csv) · [Offline tests](../test_plaxis.py)

**Validation status** — Geometry, force conservation, control flow and CSV processing have offline tests. The PLAXIS calls have yet to run against a licensed installation. No settlement predictions are published.

## Model and calculation

1. **Create the project.** The runner starts a new PLAXIS 3D model with a 40 × 40 m footprint, a 20 m soil layer and groundwater head at the base. The synthetic linear elastic soil uses E = 30 MPa, ν = 0.30 and unsaturated/saturated unit weights of 18 and 20 kN/m³. The example uses the program’s default boundary conditions.
2. **Apply the pressure profile.** The shared profile in [loads.py](loads.py) runs from 100 kPa at the center to zero at 4 m. Each ring carries the integral of 2πr p(r) across its width. The default mesh input consists of 24 triangular and 72 quadrilateral load patches. The polygonal area is smaller than the circular area, so the runner scales each pressure by Δθ / sin(Δθ) to keep the total downward force at **1,235.69 kN**.
3. **Mesh and calculate.** The initial phase has no applied surface loads. The subsequent phase resets displacements and activates the loads. The runner checks the staged pressures, requests calculation and requires successful status for both phases before opening Output.
4. **Extract settlement.** The script reads soil nodal X, Y, Z and Uz at the end of the loaded phase. It selects the original ground surface within 0.000001 m of z = 0, requires a center node and sorts by radius. Settlement in mm equals −1000 × Uz in metres. Negative settlement indicates heave.

## Offline check

Run from the repository's code directory with Python 3.10 or later. These checks use the standard library.

```sh
python plaxis/analysis.py
python -m unittest -v test_plaxis
```

The first command checks geometry only. The second uses test doubles for the PLAXIS interface and invented displacements to check export logic. To regenerate the circular pressure schedule, run `python loads.py` inside the plaxis folder.

## Licensed run

Use a dedicated PLAXIS 3D Input session on Windows. Save and close any work first. Enable the local scripting server, note its port and use the compatible Python environment supplied with your PLAXIS version. Open a terminal in the code directory.

```powershell
python plaxis/analysis.py --port 10000 --new-project runs/case01
```

Enter the scripting password at the hidden prompt. **Typing NEW replaces the active Input project.** Use a fresh output directory each time. The runner uses the Output port returned by Input. Passwords stay out of the command line and repository.

A successful run writes the PLAXIS project `radial.p3d` and its companion files, plus `settlement.csv` with x_m, y_m, z_m, radius_m, uz_m and settlement_mm. The terminal reports the center displacement as settlement and the largest downward settlement with its coordinates.

## First-run checks

Review material properties, groundwater, load signs, boundary conditions and mesh in Input. Compare the center value with Uz in Output at the same phase. Repeat with `--sectors 48 --mesh 0.05` in a new folder to check sensitivity. Check domain size separately before interpreting results. This synthetic model has no site calibration.

If an API property or command is rejected, compare it with the installed version's scripting reference. The [PLAXIS 3D reference manual](https://files.seequent.com/PLAXIS/Manuals/PLAXIS_3D/English/PLAXIS_3D_2_Reference%20Manual.pdf#page=609) describes connecting Input to Output. Bentley also documents [soil assignment](https://bentleysystems.service-now.com/community?id=kb_article_view&sysparm_article=KB0108996) and [calculation status checks](https://bentleysystems.service-now.com/community/en?id=kb_article_view&sysparm_article=KB0049695).
