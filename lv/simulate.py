"""ODE integration and visualisation helpers."""

import numpy as np
from scipy.integrate import odeint
import matplotlib.pyplot as plt


def _lv_rhs(N, _t, r, alpha):
    """Right-hand side of the LV system."""
    return (r + alpha @ N) * N


def simulate_lv(N0, r, alpha, t_end: float = 30.0, n_steps: int = 300):
    """
    Integrate the LV ODE from t = 0 to t_end.

    Returns
    -------
    t   : np.ndarray – time grid (length n_steps)
    sol : np.ndarray – simulated trajectories (n_steps × n_nodes)
    """
    t = np.linspace(0, t_end, n_steps)
    sol = odeint(_lv_rhs, N0, t, args=(r, alpha))
    return t, sol


# lv/simulate.py
def plot_lv(tids, N0, N1, t, sim, metric: str, dt_obs: float):
    """
    Scatter at t = 0 and t = dt_obs; curve runs to t[-1] = horizon.
    """
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, tid in enumerate(tids):
        ax.plot(t, sim[:, i], label=f"{tid} (model)")
        ax.scatter([0, dt_obs], [N0[i], N1[i]], marker="x")
    ax.set_xlabel("Time (days)")
    ax.set_ylabel(metric)
    ax.set_title("Lotka–Volterra fit vs. observations")
    ax.legend()
    return fig
