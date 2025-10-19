#!/usr/bin/env python3
"""
CLI entry point for the mini LV toolkit.

Example
-------
python lv_fit.py abyss.xlsx \
       --metric rate --model lasso --alpha 8e3 \
       --dt_obs 30 --horizon 90 --steps 600
"""

from pathlib import Path
import argparse
from lv import (
    read_abt,
    write_params,
    save_plot,
    fit_lv,
    simulate_lv,
    plot_lv,
    plot_alpha_network
)


def main(
    xlsx: Path,
    metric: str,
    model: str,
    alpha: float,
    dt_obs: float,
    horizon: float,
    n_steps: int,
):
    # ── 1. load data ───────────────────────────────────
    tids, N0, N1 = read_abt(xlsx, metric)
    dNdt = (N1 - N0) / dt_obs

    # ── 2. fit LV params ──────────────────────────────
    coef, reg, r, A = fit_lv(N0, dNdt, model, alpha)
    write_params(coef, Path("lv_params.csv"), reg, metric)

    # ── 3. forward simulation ─────────────────────────
    t, sim = simulate_lv(N0, r, A, t_end=horizon, n_steps=n_steps)

    # ── 4. plot & save ────────────────────────────────
    fig = plot_lv(tids, N0, N1, t, sim, metric, dt_obs=dt_obs)
    save_plot(fig, Path("lv_fit.png"))
    plot_alpha_network(tids, A, Path("lv_net.png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fit and plot a LV model.")
    parser.add_argument("xlsx", type=Path, help="Input spreadsheet (.xlsx)")
    parser.add_argument("--metric", choices=["count", "rate"], default="count")
    parser.add_argument("--model",  choices=["ridge", "lasso"], default="ridge")
    parser.add_argument("--alpha",  type=float, default=1e4,
                        help="Regularisation λ")

    parser.add_argument("--dt_obs",  type=float, default=30.0,
                        help="Observed interval ∆t between N0 and N1 (days)")
    parser.add_argument("--horizon", type=float, default=30.0,
                        help="Simulation length (days)")
    parser.add_argument("--steps",   type=int,   default=300,
                        help="Internal ODE time steps")

    args = parser.parse_args()

    main(
        xlsx=args.xlsx,
        metric=args.metric,
        model=args.model,
        alpha=args.alpha,
        dt_obs=args.dt_obs,
        horizon=args.horizon,
        n_steps=args.steps,
    )
