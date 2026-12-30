"""Two-site PFAS flushing experiment in dimensionless pore-volume time."""
import numpy as np
from scipy.integrate import solve_ivp


def flush(n=60, capacity=3.0, fast=0.4, rate=0.6, dispersion=0.01, tubing=0.08):
    """Return pore volumes, mixed outlet, cumulative export and mass error."""
    if not (n >= 2 and 0 <= fast <= 1 and capacity >= 0 and rate > 0
            and dispersion >= 0 and tubing > 0):
        raise ValueError("Invalid grid or transport parameters")
    storage = 1 + capacity * fast
    slow = capacity * (1 - fast)
    initial = np.r_[np.ones(n), np.full(n, slow), 0., 0.]

    def rhs(time, state):
        water, sorbed = state[:n], state[n:2*n]
        # Clean inflow, upwind advection, zero dispersive outflow.
        flux = np.r_[0., water[:-1] - dispersion * n * np.diff(water), water[-1]]
        exchange = rate * (slow * water - sorbed)
        mobile = (-n * np.diff(flux) - exchange) / storage
        mixed = state[-2]
        return np.r_[mobile, exchange, (water[-1] - mixed) / tubing, mixed]

    pv = np.linspace(0, 15, 301)
    sol = solve_ivp(rhs, (0, pv[-1]), initial, method="BDF", t_eval=pv,
                    rtol=1e-8, atol=1e-10)
    if not sol.success:
        raise RuntimeError(sol.message)
    water, sorbed = sol.y[:n], sol.y[n:2*n]
    outlet, exported = sol.y[-2:]
    stored = (storage * water + sorbed).mean(axis=0) + tubing * outlet
    mass = 1 + capacity
    return pv, outlet, exported / mass, (stored + exported - mass) / mass


if __name__ == "__main__":
    for fraction in (0.4, 1.0):
        pv, outlet, recovered, error = flush(fast=fraction)
        print(f"Fast fraction {fraction:.1f} | export at {pv[-1]:g} PV "
              f"{recovered[-1]:.2%} | max balance error {abs(error).max():.2e}")
