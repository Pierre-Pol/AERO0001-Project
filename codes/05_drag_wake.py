"""
Drag Mechanisms & Wake Deficit.
Clean curves only (no shaded zones, no zoom inset, no annotations),
adapted for large projector-ready slide_params.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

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
# 1. Load Extracted Wind Tunnel & XFOIL Data
# =============================================================================
df_exp = pd.read_csv(os.path.join(DATA_DIR, "wind_tunnel_summary.csv"))
df_wake_sum = pd.read_csv(os.path.join(DATA_DIR, "wind_tunnel_wake_summary.csv"))
df_wake = pd.read_csv(os.path.join(DATA_DIR, "exp_wake_profile.csv"))
df_xf_hi = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, "xfoil_polar_re_6.77e5_ncrit_9.csv"))

exp_hi = df_exp[df_exp["regime"].str.contains("High")].sort_values("AoA_deg")
exp_lo = df_exp[df_exp["regime"].str.contains("Low")].sort_values("AoA_deg")
cd_wake = float(df_wake_sum["Cd_wake"].iloc[0])


# =============================================================================
# 2. Plotting Functions (Curves Only)
# =============================================================================
def draw_cd_mechanisms(ax):
    xf = df_xf_hi[df_xf_hi["Alpha"] <= 20.0]

    # Panel Code: cd = 0
    ax.axhline(0.0, color="#555555", ls=":", label="Panel")

    # XFOIL total cd and pressure cd,p
    ax.plot(xf["Alpha"], xf["Cd"], "-", color="#1f77b4",
            label=r"XFOIL total $c_d$ ($Re=6.8\times 10^5$)")
    ax.plot(xf["Alpha"], xf["Cdp"], "--", color="#1f77b4",
            label=r"XFOIL pressure $c_{d,p}$")

    # Experimental tap pressure drag & Cobra wake total drag
    ax.plot(exp_hi["alpha_eff_deg"], exp_hi["Cdp"], "o-", color="#d62728", ms=11, lw=2.4,
            label=r"Exp. tap $c_{d,p}$ ($Re=6.8\times 10^5$)")
    ax.plot(exp_lo["alpha_eff_deg"], exp_lo["Cdp"], "s--", color="#ff7f0e", ms=10, lw=2.4, mfc="white", mew=2.4,
            label=r"Exp. tap $c_{d,p}$ ($Re=2.2\times 10^5$)")
    ax.scatter([0.0], [cd_wake], marker="*", s=380, color="#2ca02c", edgecolor="black", lw=1.2, zorder=10,
               label="Cobra wake")

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Drag coefficient, $c_d$")
    ax.set_title(r"Drag coefficient: $c_d(\alpha)$ and $c_{d,p}(\alpha)$", pad=14)
    ax.set_xlim(-0.8, 20.5)
    ax.set_ylim(-0.008, 0.275)
    ax.legend(loc="upper left", frameon=True)


def draw_wake_profile(ax):
    y_cm = df_wake["y_m"].values * 100.0
    u_rat = df_wake["u_ratio"].values

    ax.plot(u_rat, y_cm, "o-", color="#1f77b4", ms=10,
            label="Cobra probe")
    ax.axvline(1.0, color="#555555", ls="--",
               label=r"Freestream ($u / U_\infty = 1$)")

    ax.set_xlabel(r"Normalized axial velocity, $u / U_\infty$")
    ax.set_ylabel(r"Cobra probe position, $Y_P$ [cm]")
    ax.set_title(r"Cobra wake velocity profile ($\alpha = 0^\circ$, $Re \approx 6.9\times 10^5$)", pad=14)
    ax.set_xlim(0.88, 1.02)
    ax.legend(loc="lower left", frameon=True)


# =============================================================================
# 3. Save Combined 2-Panel Figure & Standalone (12x9) Figures
# =============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(23, 9), constrained_layout=True)
draw_cd_mechanisms(ax1)
draw_wake_profile(ax2)
fig.savefig(os.path.join(OUT_FIG, "drag_and_wake.pdf"), dpi=300)
plt.close(fig)

for fname, fn in [
    ("cd_breakdown.pdf", draw_cd_mechanisms),
    ("cobra_wake.pdf", draw_wake_profile),
]:
    f_s, a_s = plt.subplots(figsize=(12, 9), constrained_layout=True)
    fn(a_s)
    f_s.savefig(os.path.join(OUT_FIG, fname), dpi=300)
    plt.close(f_s)

print(f"Saved clean Slide 6 figures to {OUT_FIG}")