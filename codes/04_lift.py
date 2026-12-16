"""
Lift, Separation & Stall.
Adapted for large projector-ready slide_params (no annotations), consistent Re and alpha_eff:
  - Left panel:  cl(alpha_eff) comparing Thin Airfoil Theory, Panel Code, 2D XFOIL, and Wind Tunnel Exp.
  - Right panel: High-alpha Cp(x/c) at matched alpha_eff = 16.10 deg (Re ~ 6.8e5) + Low-Re stalled Exp.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from panel import build_panel_geometry, solve_panel

# --- Paths ---
KIT_DIR = os.path.dirname(os.path.abspath(__file__))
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
# 1. Load Extracted Data (Consistent Re and Matched alpha_eff)
# =============================================================================
df_panel = pd.read_csv(os.path.join(DATA_DIR, "panel_polar.csv"))
df_exp = pd.read_csv(os.path.join(DATA_DIR, "wind_tunnel_summary.csv"))
df_xf_hi = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, "xfoil_polar_re_6.77e5_ncrit_9.csv"))
df_xf_lo = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, "xfoil_polar_re_2.16e5_ncrit_9.csv"))

exp_hi = df_exp[df_exp["regime"].str.contains("High")].sort_values("AoA_deg")
exp_lo = df_exp[df_exp["regime"].str.contains("Low")].sort_values("AoA_deg")

# Largest experimental AoA rows (AoA_geom = 20 deg)
row_hi_max = exp_hi.iloc[-1]
row_lo_max = exp_lo.iloc[-1]
aeff_hi_max = float(row_hi_max["alpha_eff_deg"])

# Solve Panel Code at exact matched high-Re alpha_eff (16.10 deg)
geom = build_panel_geometry(n_panels=160)
p_hi_a = solve_panel(geom, aoa_deg=aeff_hi_max)

# Load XFOIL Cp at exact matched high-Re alpha_eff (16.10 deg)
xf_cp_hi = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, f"xfoil_cp_re_6.77e5_ncrit_9_aeff_{aeff_hi_max:.2f}.csv"))

# Load Experimental high-alpha Cp files
df_exp_hi20 = pd.read_csv(os.path.join(DATA_DIR, f"exp_cp_{row_hi_max['file'].replace('.dat', '.csv')}"))
df_exp_lo20 = pd.read_csv(os.path.join(DATA_DIR, f"exp_cp_{row_lo_max['file'].replace('.dat', '.csv')}"))


# =============================================================================
# 2. Plotting Functions (No Annotations)
# =============================================================================
def draw_cl_alpha_eff(ax):
    ax.plot(df_panel["Alpha"], df_panel["Cl_ThinAirfoil"], ":", color="#888888",
            label="Thin Airfoil Theory")
    ax.plot(df_panel["Alpha"], df_panel["Cl_Panel_KJ"], "--", color="#555555",
            label="Panel (Kutta-Joukowski)")
    ax.plot(df_xf_hi["Alpha"], df_xf_hi["Cl"], "-", color="#1f77b4",
            label=r"XFOIL ($Re = 6.8\times 10^5$)")
    ax.plot(exp_hi["alpha_eff_deg"], exp_hi["Cl"], "o-", color="#d62728", ms=11, lw=2.4,
            label=r"Exp. ($Re \approx 6.8\times 10^5$)")
    ax.plot(exp_lo["alpha_eff_deg"], exp_lo["Cl"], "o-", color="#ff7f0e", ms=11, lw=2.4,
            label=r"Exp. ($Re \approx 2.2\times 10^5$)")

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Lift coefficient, $c_l$")
    ax.set_title(r"Lift curve $c_l(\alpha)$ ($Re \approx 6.8\times 10^5$)", pad=14)
    ax.set_xlim(-0.5, 21.5)
    ax.set_ylim(-0.05, 2.55)
    ax.legend(loc="upper left", frameon=True)

# =============================================================================
# 2. Save Combined 2-Panel Figure & Standalone (12x9) Figures
# =============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(23, 9), constrained_layout=True)
draw_cl_alpha_eff(ax1)
fig.savefig(os.path.join(OUT_FIG, "lift_separation_stall.pdf"), dpi=300)
plt.close(fig)

for fname, fn in [
    ("cl_alpha_eff.pdf", draw_cl_alpha_eff),
]:
    f_s, a_s = plt.subplots(figsize=(12, 9), constrained_layout=True)
    fn(a_s)
    f_s.savefig(os.path.join(OUT_FIG, fname), dpi=300)
    plt.close(f_s)

print(f"Saved clean Slide 5 figures to {OUT_FIG}")