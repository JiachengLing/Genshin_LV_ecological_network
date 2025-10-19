# Genshin_LV_ecological_network
Python toolkit for Genshin-Impact Abyss squad ecology — fits Lotka-Volterra models, simulates &amp; visualizes interaction networks.

A minimal, reproducible pipeline for treating **Genshin Impact Abyss squad
usage data** as an ecological network and fitting a Lotka–Volterra (LV)
interaction model.  
Outputs:

* **`lv_params.csv`** – intrinsic growth rates *r* and interaction matrix *α*
* **`lv_fit.png`** – simulated trajectories vs. observations
* **`lv_net.png`** – directed graph of *α* (green = positive, red = negative)

---

## Quick start

```bash
# 0) create venv (optional)
python -m venv venv && source venv/bin/activate   # Win: venv\Scripts\activate

# 1) install deps
pip install -r requirements.txt   # numpy, pandas, scipy, scikit-learn, matplotlib, networkx, openpyxl

# 2) prepare your spreadsheet (see format below)
cp abyss_example_inv.xlsx abyss.xlsx

# 3) run – default: counts, ridge λ=1e4, horizon=30 d
python lv_fit.py abyss.xlsx

# 4) inspect results
open lv_fit.png
open lv_net.png
cat  lv_params.csv

```

Typical options:


```bash
# use usage rates instead of counts
python lv_fit.py abyss_example.xlsx --metric rate

# lasso with custom λ
python lv_fit.py abyss_example.xlsx --model lasso --alpha 800

# observed window 30 d, but simulate 60 d ahead
python lv_fit.py abyss_example.xlsx --dt_obs 30 --horizon 60
```

## Directory layout (minimal)

```
 Genshin_LV_ecological_network/
├── lv/                  # reusable Python package
│   ├── __init__.py
│   ├── io.py            # read/write spreadsheets & csv/png
│   ├── model.py         # build design matrix, Ridge/Lasso fit
│   ├── simulate.py      # LV ODE + plotting
│   └── network.py       # α → NetworkX graph (curved negatives)
│
├── lv_fit.py            # CLI glue, combines all pieces
├── requirements.txt
└── README.md
```

## Input data format
```markdown
### Example (Counts mode)

| TID   | N0  | N30 |
|-------|-----|-----|
| INKF  | 5163| 1152|
| INSF  | 4669| 1739|
| NKFO  | 5000| 828 |
| NRKF  | 3736| 404 |
| NRSF  | 2858| 2984|
| inv_1 |    1| 7130|

<!-- Or if you would like to use use rate -->
### Example (Rate mode)

| TID   | rate_0 | rate_30 |
|-------|--------|---------|
| INKF  | 0.284  | 0.052   |
| INSF  | 0.266  | 0.083   |
| …     | …     | …       |
| inv_1 | 0.001  | 0.403   |

```
Check the abyss_example.xlsx, which is a runable example!

## Output files

```markdown
### Output files

| File            | Contents                                                                                            |
|-----------------|-----------------------------------------------------------------------------------------------------|
| **lv_params.csv** | `r_i` and `α_ij` (flattened), plus model & λ metadata                                              |
| **lv_fit.png**    | Curves = simulation; × = observations                                                             |
| **lv_net.png**    | Directed graph:<br>green straight = α > 0, red curved = α < 0;<br>width ∝ \|α\|                   |

```

## How it works – under the hood

1. **Linearise LV** `dN_i/dt = r_i·N_i + Σ α_ij·N_i·N_j`
2. **Design matrix** `X` contains `N_i` and `N_i·N_j` terms evaluated  
at *t = 0* (or window start).
3. **Ridge / Lasso** solves `y = Xβ` with optional regularisation.
4. **ODE** (`scipy.odeint`) integrates the fitted system up to `--horizon`.
5. **NetworkX** renders the α-matrix:  
straight green (+), curved red (–).

---

## Extending

* **More windows / Kalman filter** – create a state-space wrapper around  
`simulate.py`.
* **Bayesian fit** – swap `model.py` for a PyMC or Stan version to get  
posteriors and credible intervals.
* **Interactive dashboard** – embed `lv` package in a Streamlit app for  
parameter sliders and live plots.

## Lisence
MIT - use it, fork it, drop me a pull request if you add cool features!
