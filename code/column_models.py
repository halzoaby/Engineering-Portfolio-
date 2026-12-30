"""Fit two independent synthetic column tests and plot their responses."""

import numpy as np
from scipy.optimize import curve_fit, least_squares
from scipy.special import expit


def breakthrough(pv, pv50, steepness):
    """Relative concentration during continuous injection."""
    return expit(steepness * (np.asarray(pv) - pv50))


def release(pv, amplitude, decay, gap, scale, rise, slow_decay):
    """Transient peak and persistent tail during flushing."""
    pv = np.asarray(pv, dtype=float)
    peak = amplitude * (np.exp(-decay * pv) - np.exp(-(decay + gap) * pv))
    tail = scale * (1 - np.exp(-rise * pv)) * np.exp(-slow_decay * pv)
    return peak + tail


def synthetic_tests(seed=42):
    rng = np.random.default_rng(seed)
    pv = np.linspace(0, 12, 61)
    injection = breakthrough(pv, 4, 1.4) + rng.normal(0, 0.015, pv.size)
    flushing = release(pv, 1.4, 0.9, 2, 0.23, 0.7, 0.13)
    return pv, np.clip(injection, 0, 1), flushing * rng.lognormal(0, 0.05, pv.size)


def fit(pv, injection, flushing):
    logistic, _ = curve_fit(breakthrough, pv, injection, p0=[np.median(pv), 1],
                            bounds=(0, np.inf))

    def residuals(params):
        return np.log(release(pv, *params) + 1e-6) - np.log(flushing + 1e-6)

    result = least_squares(residuals, [1, 1, 1, 0.2, 1, 0.1],
                           bounds=(0, np.inf), loss="soft_l1")
    if not result.success:
        raise RuntimeError(result.message)
    return logistic, result.x


def main():
    import matplotlib.pyplot as plt

    pv, injection, flushing = synthetic_tests()
    logistic, transient = fit(pv, injection, flushing)
    print(f"50% breakthrough at {logistic[0]:.2f} pore volumes")
    grid = np.linspace(0, pv.max(), 500)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    panels = [
        ("Continuous injection", injection, breakthrough(grid, *logistic), "#00766e"),
        ("Flushing", flushing, release(grid, *transient), "#b44618"),
    ]
    for ax, (title, observed, predicted, color) in zip(axes, panels):
        ax.set_title(title, loc="left", weight="bold", color="#163250")
        ax.scatter(pv, observed, s=16, color="#163250", label="Synthetic data")
        ax.plot(grid, predicted, color=color, lw=2.5, label="Fit")
        ax.set(xlabel="Pore volumes", ylabel="Relative concentration", xlim=(0, 12))
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.2)
        ax.legend(frameon=False, loc="lower right" if ax is axes[0] else "upper right")
    axes[0].plot([0, logistic[0], logistic[0]], [0.5, 0.5, 0], "--", color="gray")
    axes[0].text(logistic[0] + 0.3, 0.44, f"50% at {logistic[0]:.2f} PV")
    fig.savefig("column_models.png", dpi=160)


if __name__ == "__main__":
    main()
