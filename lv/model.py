"""
Design-matrix construction and parametric fitting
for the linearised Lotka–Volterra system.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge, Lasso


def build_X(N0: np.ndarray):
    """
    Construct the design matrix X (n × p) and column names for
    a classic LV linear form:

        dN_i/dt = r_i * N_i  +  Σ_{j≠i} α_ij * N_i * N_j

    The order of columns is:
        [r_0, …, r_{n-1}, α_0_1, α_0_2, …, α_{n-1}_{n-2}]
    """
    n = len(N0)
    cols, X = [], np.zeros((n, n + n * (n - 1)))

    # r_i * N_i terms
    for i in range(n):
        cols.append(f"r_{i}")
        X[i, i] = N0[i]

    # α_ij * N_i * N_j terms
    offset = n
    for i in range(n):
        k = 0
        for j in range(n):
            if i == j:
                continue
            cols.append(f"alpha_{i}_{j}")
            col = offset + i * (n - 1) + k
            X[i, col] = N0[i] * N0[j]
            k += 1
    return X, cols


def fit_lv(N0, dNdt, model: str = "ridge", alpha: float = 1e4):
    """
    Fit a linearised LV system using Ridge or Lasso.

    Returns
    -------
    coef   : pd.Series   – flattened parameters (same order as build_X)
    reg    : fitted sklearn model
    r      : np.ndarray – intrinsic growth rates  (shape n)
    alphaM : np.ndarray – interaction matrix      (shape n × n, diag = 0)
    """
    X, colnames = build_X(N0)

    reg = (
        Lasso(alpha=alpha, fit_intercept=False, max_iter=10_000)
        if model == "lasso"
        else Ridge(alpha=alpha, fit_intercept=False)
    )
    reg.fit(X, dNdt)
    coef = pd.Series(reg.coef_, index=colnames)

    n = len(N0)
    r = coef.iloc[:n].values
    alpha_mat = np.zeros((n, n))
    k = n
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            alpha_mat[i, j] = coef.iloc[k]
            k += 1
    return coef, reg, r, alpha_mat
