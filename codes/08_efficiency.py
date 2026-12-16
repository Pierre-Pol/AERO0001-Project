"""
Slide 8: Aerodynamic Efficiency (cl / cd) vs. alpha_eff across Re and Ncrit.
Clean curves only (no annotations, no shaded bands), adapted for large projector-ready slide_params:
  - Left panel:  cl/cd vs alpha_eff across Reynolds numbers (XFOIL Re = 1.5e5 .. 6.77e5)
                 overlaid with Wind Tunnel Exp (cl / cd,p).
  - Right panel: cl/cd vs alpha_eff across Ncrit = [5, 7, 9, 11, 13] at Re = 3.0e5.
  - Saves optimal efficiency summary table to extracted_data/efficiency_summary.csv.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# --- Paths ---
KIT_DIR = os.path.dirname(os.path.abspath(__file__))
XFOIL_DIR = os.path.join(KIT_DIR, "..", "XFOIL", "xfoilResults")
DATA_DIR = os.path.join(KIT_DIR, "extracted_data")
XFOIL_MATCH_DIR = os.path.join(DATA_DIR, "xfoil_exp_match")
OUT_FIG = os.path.join(KIT_DIR, "figures")
os.makedirs(OUT_FIG, exist_ok=True)

slide_params = {
    # Text Sizes (Large for projector visibility)
    "font.size": 20,
    "axes.labelsize": 26,
    "axes.titlesize": 24,
    "xtick.labelsize": 20,
    "ytick.labelsize": 20,
    "legend.fontsize": 17,

    # Dark grey axes
    "axes.edgecolor": "#7D7D7D",
    "xtick.color": "#7D7D7D",
    "ytick.color": "#7D7D7D",
    "axes.labelcolor": "#7D7D7D",

    # Line & Marker Geometries (Thick for projectors)
    "lines.linewidth": 3.0,
    "lines.markersize": 10,
    "lines.markeredgewidth": 0,

    # Structural Geometries
    "axes.linewidth": 2.0,
    "xtick.major.width": 2.0,
    "ytick.major.width": 2.0,
    "xtick.major.size": 8.0,
    "ytick.major.size": 8.0,

    # Grid & Slide Aesthetics
    "axes.grid": True,
    "grid.linestyle": "--",
    "grid.alpha": 0.4,
    "font.family": "sans-serif",
    "figure.figsize": (12, 9),
}
plt.rcParams.update(slide_params)

# =============================================================================
# 1. Load Wind Tunnel Summary & XFOIL Polars
# =============================================================================
df_exp = pd.read_csv(os.path.join(DATA_DIR, "wind_tunnel_summary.csv"))
df_exp["LD_tap"] = df_exp["Cl"] / df_exp["Cdp"]
exp_hi = df_exp[df_exp["regime"].str.contains("High")].sort_values("AoA_deg")
exp_lo = df_exp[df_exp["regime"].str.contains("Low")].sort_values("AoA_deg")

re_cases = [
    (1.5e5, os.path.join(XFOIL_DIR, "naca0018_viscous_re_1.5e+05_ncrit_9.0.csv")),
    (3.0e5, os.path.join(XFOIL_DIR, "naca0018_viscous_re_3.0e+05_ncrit_9.0.csv")),
    (4.5e5, os.path.join(XFOIL_DIR, "naca0018_viscous_re_4.5e+05_ncrit_9.0.csv")),
    (6.77e5, os.path.join(XFOIL_MATCH_DIR, "xfoil_polar_re_6.77e5_ncrit_9.csv")),
]
ncrit_list = [5.0, 7.0, 9.0, 11.0, 13.0]

summary_rows = []
re_dfs = []
for re_val, path in re_cases:
    df = pd.read_csv(path)
    df["LD"] = np.where(df["Cd"] > 0, df["Cl"] / df["Cd"], np.nan)
    re_dfs.append((re_val, df))
    i_opt = df["LD"].idxmax()
    i_st = df["Cl"].idxmax()
    summary_rows.append({
        "Sweep": "Re (Ncrit=9)",
        "Re": re_val,
        "Ncrit": 9.0,
        "LD_max": round(float(df.loc[i_opt, "LD"]), 1),
        "alpha_opt_deg": round(float(df.loc[i_opt, "Alpha"]), 2),
        "alpha_stall_deg": round(float(df.loc[i_st, "Alpha"]), 2),
        "stall_margin_deg": round(float(df.loc[i_st, "Alpha"] - df.loc[i_opt, "Alpha"]), 2),
    })

nc_dfs = []
for nc in ncrit_list:
    df = pd.read_csv(os.path.join(XFOIL_DIR, f"naca0018_viscous_re_3.0e+05_ncrit_{nc:.1f}.csv"))
    df["LD"] = np.where(df["Cd"] > 0, df["Cl"] / df["Cd"], np.nan)
    nc_dfs.append((nc, df))
    i_opt = df["LD"].idxmax()
    i_st = df["Cl"].idxmax()
    summary_rows.append({
        "Sweep": "Ncrit (Re=3e5)",
        "Re": 3.0e5,
        "Ncrit": nc,
        "LD_max": round(float(df.loc[i_opt, "LD"]), 1),
        "alpha_opt_deg": round(float(df.loc[i_opt, "Alpha"]), 2),
        "alpha_stall_deg": round(float(df.loc[i_st, "Alpha"]), 2),
        "stall_margin_deg": round(float(df.loc[i_st, "Alpha"] - df.loc[i_opt, "Alpha"]), 2),
    })

df_eff = pd.DataFrame(summary_rows)
df_eff.to_csv(os.path.join(DATA_DIR, "efficiency_summary.csv"), index=False)


# =============================================================================
# 2. Plotting Functions (Curves Only, No Annotations)
# =============================================================================
def draw_effi_re(ax):
    colors_re = ["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728"]
    for color, (re_val, df) in zip(colors_re, re_dfs):
        sub = df[(df["Alpha"] >= 0.0) & (df["Alpha"] <= 22.0)]
        ax.plot(sub["Alpha"], sub["LD"], "-", color=color,
                label=rf"XFOIL ($Re = {re_val/1e5:.1f}\times 10^5$)")

    # Overlay experimental cl/cd,p (3D finite wing tap drag)
    ax.plot(exp_hi["alpha_eff_deg"], exp_hi["LD_tap"], "o-", color="#d62728", ms=11, lw=2.4,
            label=r"Exp. ($Re \approx 6.8\times 10^5$)")
    ax.plot(exp_lo["alpha_eff_deg"], exp_lo["LD_tap"], "s--", color="#1f77b4", ms=10, lw=2.4, mfc="white", mew=2.4,
            label=r"Exp. ($Re \approx 2.2\times 10^5$)")

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Aerodynamic efficiency, $c_l / c_d$")
    ax.set_title(r"Efficiency vs. Reynolds number ($N_{\mathrm{crit}} = 9$)", pad=14)
    ax.set_xlim(-0.5, 22.0)
    ax.set_ylim(-2.0, 84.0)
    ax.legend(loc="upper right", frameon=True)


def draw_effi_ncrit(ax):
    colors_nc = ["#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e", "#d62728"]
    for color, (nc, df) in zip(colors_nc, nc_dfs):
        sub = df[(df["Alpha"] >= 0.0) & (df["Alpha"] <= 22.0)]
        ax.plot(sub["Alpha"], sub["LD"], "-", color=color,
                label=rf"$N_{{\mathrm{{crit}}}} = {nc:.0f}$")

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Aerodynamic efficiency, $c_l / c_d$")
    ax.set_title(r"Efficiency vs. $N_{\mathrm{crit}}$ ($Re = 3.0\times 10^5$)", pad=14)
    ax.set_xlim(-0.5, 22.0)
    ax.set_ylim(-2.0, 66.0)
    ax.legend(loc="upper right", frameon=True)


# =============================================================================
# 3. Save Combined 2-Panel Figure & Standalone (12x9) Figures
# =============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(23, 9), constrained_layout=True)
draw_effi_re(ax1)
draw_effi_ncrit(ax2)
fig.savefig(os.path.join(OUT_FIG, "aerodynamic_efficiency.pdf"), dpi=300)
plt.close(fig)

for fname, fn in [
    ("effi_re.pdf", draw_effi_re),
    ("effi_ncrit.pdf", draw_effi_ncrit),
]:
    f_s, a_s = plt.subplots(figsize=(12, 9), constrained_layout=True)
    fn(a_s)
    f_s.savefig(os.path.join(OUT_FIG, fname), dpi=300)
    plt.close(f_s)

print(f"Saved clean Slide 8 figures to {OUT_FIG}")