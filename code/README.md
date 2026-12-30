# Engineering examples in Python

[![Synthetic pressure, settlement, transport and tank geometry examples](gallery.png)](gallery.png)

| Project | What the example does |
| --- | --- |
| [PLAXIS 3D automation](plaxis/) | Scripts model creation, staged analysis and settlement export. Tested offline only. |
| [Settlement analysis](settlement/) | Identifies the soil layers contributing most to immediate settlement. |
| [PFAS transport](pfas/) | Compares equilibrium and two-site flushing with a mass balance. |
| [Parametric CAD](cad/) | Generates an editable DXF of two tank foundations and their support zones. |

The settlement and transport examples adapt existing calculations. The PLAXIS automation and CAD examples are new implementations of my workflows. All four use synthetic inputs for demonstration.

### Run the projects

From the repository root with Python 3.12 on macOS or Linux, run

```sh
cd code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
(cd plaxis && python loads.py)
python settlement/settlement.py
python pfas/transport.py
(cd cad && python tank.py)
python gallery.py
```

[Project tests](test_projects.py) · [Gallery source](gallery.py) · [Portfolio](../)

## Fitting soil column experiments in Python

[Portfolio](../) · [Source](column_models.py) · [Tests](test_column_models.py)

These examples adapt my column analysis scripts to two independent synthetic experiments. One pore volume (PV) is a volume of water equal to the connected pore space in the saturated column.

![Synthetic column observations and fitted responses](column_models.png)

### Continuous injection

A logistic curve describes the rise in outlet concentration relative to the inlet. SciPy fits the midpoint and steepness by bounded least squares. The estimated midpoint is **3.99 PV**, close to the **4.00 PV** used to generate the observations.

### Flushing

The outlet response combines an early peak and a slowly declining tail. Fitting log concentrations gives small late-time values more influence than a fit on the original scale. A small offset keeps the logarithm finite at zero. The individual rates can trade off against one another, so a close fit alone cannot establish a release mechanism.

Run `python column_models.py` from the same code directory. The script uses a fixed random seed, prints the breakthrough midpoint and writes `column_models.png`. The tests check the logistic midpoint, release at the start and end of flushing, and recovery of the synthetic curves. No experimental files are required.

These examples illustrate curve fitting only. They contain no site measurements and cannot predict field performance.
