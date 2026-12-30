# Fitting soil column experiments in Python

[Portfolio](../) · [Source](column_models.py) · [Tests](test_column_models.py)

These examples adapt my column analysis scripts to two independent synthetic experiments. One pore volume (PV) is a volume of water equal to the connected pore space in the saturated column.

![Synthetic column observations and fitted responses](column_models.png)

### Continuous injection

A logistic curve describes the rise in outlet concentration relative to the inlet. SciPy fits the midpoint and steepness by bounded least squares. The estimated midpoint is **3.99 PV**, close to the **4.00 PV** used to generate the observations.

### Flushing

The outlet response combines an early peak and a slowly declining tail. Fitting log concentrations gives small late-time values more influence than a fit on the original scale. A small offset keeps the logarithm finite at zero. The individual rates can trade off against one another, so a close fit alone cannot establish a release mechanism.

### Reproduce the figure

From the repository root, run the following with Python 3.12 on macOS or Linux.

```sh
cd code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python column_models.py
```

The script uses a fixed random seed, prints the breakthrough midpoint and writes `column_models.png`. The tests check the logistic midpoint, release at the start and end of flushing, and recovery of the synthetic curves. No experimental files are required.

These examples illustrate curve fitting only. They contain no site measurements and cannot predict field performance.
