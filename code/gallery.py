"""Render all four synthetic examples from the code directory."""
import matplotlib.pyplot as plt
import numpy as np

from cad.tank import plan
from pfas.transport import flush
from plaxis.loads import PROFILE, rings
from settlement.settlement import increments

navy, teal, rust = "#173453", "#00776d", "#b34718"
plt.rcParams.update({"text.color": navy, "axes.labelcolor": navy,
                     "axes.spines.top": False, "axes.spines.right": False})
fig, panels = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
a, b, c, d = panels.flat
for ax, title in zip(panels.flat, ["PLAXIS load preparation", "Immediate settlement",
                                    "PFAS flushing", "Tank foundation plan"]):
    ax.set_title(title, loc="left", weight="bold", color=navy, pad=12)
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.2)
for lo, hi, qz, _ in rings():
    a.bar(lo, -qz, width=hi-lo, align="edge", color="#a2dcd2", edgecolor=teal)
a.plot(*zip(*PROFILE), "o-", color=navy, label="Input profile")
a.set(xlabel="Radius (m)", ylabel="Downward pressure (kPa)")
a.legend(frameon=False)
depth, mm = zip(*increments())
b.barh(range(4), mm, color=teal)
b.set_yticks(range(4), [f"{x:g}–{y:g}" for x, y in zip([0, *depth], depth)])
b.invert_yaxis()
b.set(xlabel="Layer contribution (mm)", ylabel="Depth (m)", xlim=(0, 4.4))
for i, value in enumerate(mm):
    b.text(value+0.08, i, f"{value:.2f}", va="center")
for fast, label, color in [(1, "Equilibrium", navy), (0.4, "Two-site", rust)]:
    pv, outlet, _, _ = flush(fast=fast)
    c.plot(pv, outlet, label=label, color=color, lw=2.5)
c.set(xlabel="Pore volumes flushed", ylabel="Normalized outlet concentration")
c.legend(frameon=False)
for circle in plan().modelspace().query("CIRCLE"):
    x = circle.dxf.center.x
    d.add_patch(plt.Circle((x, 0), circle.dxf.radius, fill=False,
                           color=navy if circle.dxf.layer == "FOOTPRINT" else teal, lw=2))
for x, name in [(-7, "T1"), (7, "T2")]:
    d.plot([x, x], [-6, 6], "--", color="gray", lw=0.8)
    d.text(x, 0, name, ha="center", va="center", backgroundcolor="white")
d.set(aspect="equal", xlim=(-14, 14), ylim=(-7, 7), xlabel="Plan coordinates (m)")
fig.savefig("gallery.png", dpi=160)
