"""I/O utilities for the Abyss-LV project."""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def read_abt(xlsx: Path, metric: str = "count"):
    """
    Read a HoYoLab Abyss spreadsheet and return
    (team IDs, value at t = 0 d, value at t = 30 d).

    The file must contain either:
        ─ 'N0'     / 'N30'     if metric == 'count'
        ─ 'rate_0' / 'rate_30' if metric == 'rate'
    """
    df = pd.read_excel(xlsx, engine="openpyxl")
    cols = ("N0", "N30") if metric == "count" else ("rate_0", "rate_30")
    df = df.loc[:, ["TID", *cols]].set_index("TID")

    tids = df.index.tolist()
    return tids, df[cols[0]].astype(float).values, df[cols[1]].astype(float).values


def write_params(param_series: pd.Series, out_csv: Path, reg, metric: str):
    """
    Save parameter estimates to CSV, including model type,
    regularisation strength, and the metric used.
    """
    df = (
        param_series.to_frame("estimate")
        .assign(model=type(reg).__name__, reg_alpha=reg.alpha, metric=metric)
    )
    df.to_csv(out_csv, float_format="%.6g")
    print(f"[+] Parameters written to {out_csv}")


def save_plot(fig, out_png: Path):
    """Save and close a matplotlib figure."""
    fig.tight_layout()
    fig.savefig(out_png, dpi=300)
    print(f"[+] Plot saved as {out_png}")
    plt.close(fig)
