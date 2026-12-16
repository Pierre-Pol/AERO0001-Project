"""
Pressure Distribution (alpha = 0, moderate alpha > 0, max experimental alpha)
         and Quarter-Chord Moment.
Adapted for large projector-ready slide_params (no annotations).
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
# 1. Load Extracted Wind Tunnel & XFOIL Data (Consistent High-Re = 6.77e5)
# =============================================================================
df_exp = pd.read_csv(os.path.join(DATA_DIR, "wind_tunnel_summary.csv"))
exp_hi = df_exp[df_exp["regime"].str.contains("High")].sort_values("AoA_deg")
exp_lo = df_exp[df_exp["regime"].str.contains("Low")].sort_values("AoA_deg")

df_xf_hi = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, "xfoil_polar_re_6.77e5_ncrit_9.csv"))
df_xf_lo = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, "xfoil_polar_re_2.16e5_ncrit_9.csv"))

# Pick High-Re AoA = 0 deg, AoA = 10 deg, and largest experimental AoA (20 deg)
row_0 = exp_hi[exp_hi["AoA_deg"] == 0.0].iloc[0]
row_10 = exp_hi[exp_hi["AoA_deg"] == 10.0].iloc[0]
row_max = exp_hi.iloc[-1]

aeff_0 = float(row_0["alpha_eff_deg"])
aeff_10 = float(row_10["alpha_eff_deg"])
aeff_max = float(row_max["alpha_eff_deg"])

df_exp_cp0 = pd.read_csv(os.path.join(DATA_DIR, f"exp_cp_{row_0['file'].replace('.dat', '.csv')}"))
df_exp_cp10 = pd.read_csv(os.path.join(DATA_DIR, f"exp_cp_{row_10['file'].replace('.dat', '.csv')}"))
df_exp_cpmax = pd.read_csv(os.path.join(DATA_DIR, f"exp_cp_{row_max['file'].replace('.dat', '.csv')}"))

# Matched XFOIL Cp curves (same Re = 6.77e5, same alpha_eff)
df_xf_cp0 = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, "xfoil_cp_re_6.77e5_ncrit_9_alfa_0.csv"))
df_xf_cp10 = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, f"xfoil_cp_re_6.77e5_ncrit_9_aeff_{aeff_10:.2f}.csv"))
df_xf_cpmax = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, f"xfoil_cp_re_6.77e5_ncrit_9_aeff_{aeff_max:.2f}.csv"))

# =============================================================================
# 2. Solve Panel Code at Exact Matched alpha_eff & Compute Panel Polar
# =============================================================================
geom = build_panel_geometry(n_panels=160)
p_res0 = solve_panel(geom, aoa_deg=aeff_0)
p_res10 = solve_panel(geom, aoa_deg=aeff_10)
p_resmax = solve_panel(geom, aoa_deg=aeff_max)

alphas_panel = np.arange(0.0, 22.0, 1.0)
cm_panel = [solve_panel(geom, aoa_deg=float(a))["cm_c4"] for a in alphas_panel]

# =============================================================================
# 3. Plotting Functions (No Annotations)
# =============================================================================
def draw_cp_zero(ax):
    up = df_exp_cp0[df_exp_cp0["y_c"] >= 0].sort_values("x_c")
    lo = df_exp_cp0[df_exp_cp0["y_c"] < 0].sort_values("x_c")

    ax.plot(p_res0["x_c"], p_res0["cp"], "--", color="#555555",
            label="Panel")
    ax.plot(df_xf_cp0["x"], df_xf_cp0["Cp"], "-", color="#1f77b4",
            label=r"XFOIL ($Re=6.8\times 10^5$)")
    ax.plot(up["x_c"], up["Cp"], "o-", color="#d62728", lw=2.2,
            label="Exp. Upper")
    ax.plot(lo["x_c"], lo["Cp"], "s-", color="#ff7f0e", lw=2.2, mfc="white", mew=2.2,
            label="Exp. Lower")

    ax.invert_yaxis()
    ax.set_xlabel(r"Chordwise position, $x/c$")
    ax.set_ylabel(r"Pressure coefficient, $C_p$")
    ax.set_title(r"$C_p(x/c)$ at $\alpha = 0^\circ$ ($Re \approx 6.8\times 10^5$)", pad=14)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(1.15, -1.05)
    ax.legend(loc="lower right", frameon=True)


def draw_cp_positive(ax):
    up = df_exp_cp10[df_exp_cp10["y_c"] >= 0].sort_values("x_c")
    lo = df_exp_cp10[df_exp_cp10["y_c"] < 0].sort_values("x_c")

    ax.plot(p_res10["x_c"], p_res10["cp"], "--", color="#555555",
            label="Panel")
    ax.plot(df_xf_cp10["x"], df_xf_cp10["Cp"], "-", color="#1f77b4",
            label=r"XFOIL ($Re=6.8\times 10^5$)")
    ax.plot(up["x_c"], up["Cp"], "o-", color="#d62728", lw=2.2,
            label="Exp. Upper")
    ax.plot(lo["x_c"], lo["Cp"], "s-", color="#ff7f0e", lw=2.2, mfc="white", mew=2.2,
            label="Exp. Lower")

    ax.invert_yaxis()
    ax.set_xlabel(r"Chordwise position, $x/c$")
    ax.set_ylabel(r"Pressure coefficient, $C_p$")
    ax.set_title(rf"$C_p(x/c)$ at $\alpha = {aeff_10:.2f}^\circ$ ($Re \approx 6.8\times 10^5$)", pad=14)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(1.15, -2.75)
    ax.legend(loc="lower right", frameon=True)


def draw_cp_max_aoa(ax):
    up = df_exp_cpmax[df_exp_cpmax["y_c"] >= 0].sort_values("x_c")
    lo = df_exp_cpmax[df_exp_cpmax["y_c"] < 0].sort_values("x_c")

    ax.plot(p_resmax["x_c"], p_resmax["cp"], "--", color="#555555",
            label="Panel")
    ax.plot(df_xf_cpmax["x"], df_xf_cpmax["Cp"], "-", color="#1f77b4",
            label=r"XFOIL ($Re=6.8\times 10^5$)")
    ax.plot(up["x_c"], up["Cp"], "o-", color="#d62728", lw=2.2,
            label="Exp. Upper")
    ax.plot(lo["x_c"], lo["Cp"], "s-", color="#ff7f0e", lw=2.2, mfc="white", mew=2.2,
            label="Exp. Lower")

    ax.invert_yaxis()
    ax.set_xlabel(r"Chordwise position, $x/c$")
    ax.set_ylabel(r"Pressure coefficient, $C_p$")
    ax.set_title(rf"$C_p(x/c)$ at $\alpha = {aeff_max:.2f}^\circ$ ($Re \approx 6.8\times 10^5$)", pad=14)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(1.2, -9.2)
    ax.legend(loc="upper right", frameon=True)


def draw_cm_curve(ax):
    ax.axhline(0.0, color="black", lw=2.0, ls=":", label="Thin Airfoil Theory")
    ax.plot(alphas_panel, cm_panel, "--", color="#555555", label="Panel")
    ax.plot(df_xf_hi["Alpha"], df_xf_hi["Cm"], "-", color="#1f77b4", label=r"XFOIL ($Re = 6.8\times 10^5$)")
    ax.plot(df_xf_lo["Alpha"], df_xf_lo["Cm"], "-.", color="#6baed6", label=r"XFOIL ($Re = 2.2\times 10^5$)")
    ax.plot(exp_hi["alpha_eff_deg"], exp_hi["Cm_c4"], "o-", color="#d62728", ms=11, lw=2.4, label=r"Exp. ($Re = 6.8\times 10^5$)")
    ax.plot(exp_lo["alpha_eff_deg"], exp_lo["Cm_c4"], "s--", color="#ff7f0e", ms=10, lw=2.4, mfc="white", mew=2.4, label=r"Exp. ($Re = 2.2\times 10^5$)")

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Pitching moment coefficient, $c_{m,c/4}$")
    ax.set_title(r"Pitching moment coefficient, $c_{m,c/4}(\alpha)$", pad=14)
    ax.set_xlim(-0.5, 21.0)
    ax.set_ylim(-0.08, 0.065)
    ax.legend(loc="lower left", frameon=True, ncol=2)


# =============================================================================
# 4. Save Combined 2x2 Figure & Standalone (12x9) Figures
# =============================================================================
fig, axes = plt.subplots(2, 2, figsize=(23, 17.5), constrained_layout=True)
draw_cp_zero(axes[0, 0])
draw_cp_positive(axes[0, 1])
draw_cp_max_aoa(axes[1, 0])
draw_cm_curve(axes[1, 1])
fig.savefig(os.path.join(OUT_FIG, "pressure_and_moment.pdf"), dpi=300)
plt.close(fig)

for fname, fn in [
    ("cp_alpha0.pdf", draw_cp_zero),
    ("cp_aeff.pdf", draw_cp_positive),
    ("cp_max_aeff.pdf", draw_cp_max_aoa),
    ("cm_alpha_eff.pdf", draw_cm_curve),
]:
    f_s, a_s = plt.subplots(figsize=(12, 9), constrained_layout=True)
    fn(a_s)
    f_s.savefig(os.path.join(OUT_FIG, fname), dpi=300)
    plt.close(f_s)

print(f"Saved clean Slide 3 figures to {OUT_FIG}")