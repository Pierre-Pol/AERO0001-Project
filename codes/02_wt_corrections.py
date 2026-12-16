"""
Airfoil geometry with pressure taps & evolution of the induced angle of attack alpha_i(alpha).
Uses data extracted by 01_extract_wind_tunnel.py:
- extracted_data/wind_tunnel_summary.csv
- extracted_data/exp_cp_*.csv
- extracted_data/xfoil_exp_match/xfoil_polar_*.csv
"""

import os
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# --- Paths ---
KIT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(KIT_DIR, "extracted_data")
OUT_FIG = os.path.join(KIT_DIR, "figures")
os.makedirs(OUT_FIG, exist_ok=True)

# --- Plot parameters adapted for presentation slides ---
slide_params = {
    "font.size": 20,
    "axes.labelsize": 26,
    "axes.titlesize": 24,
    "xtick.labelsize": 20,
    "ytick.labelsize": 20,
    "legend.fontsize": 17,
    "axes.edgecolor": "#7D7D7D",
    "xtick.color": "#7D7D7D",
    "ytick.color": "#7D7D7D",
    "axes.labelcolor": "#7D7D7D",
    "lines.linewidth": 3.0,
    "lines.markersize": 10,
    "lines.markeredgewidth": 0,
    "axes.linewidth": 2.0,
    "xtick.major.width": 2.0,
    "ytick.major.width": 2.0,
    "xtick.major.size": 8.0,
    "ytick.major.size": 8.0,
    "axes.grid": True,
    "grid.linestyle": "--",
    "grid.alpha": 0.4,
    "font.family": "sans-serif",
    "figure.figsize": (12, 9),
}
plt.rcParams.update(slide_params)

# =============================================================================
# 1. Load extracted data
# =============================================================================
df_exp = pd.read_csv(os.path.join(DATA_DIR, "wind_tunnel_summary.csv"))
exp_lo = df_exp[df_exp["regime"].str.contains("Low")].sort_values("AoA_deg")
exp_hi = df_exp[df_exp["regime"].str.contains("High")].sort_values("AoA_deg")

# Retrieve pressure tap coordinates from the first CSV file
cp_files = sorted(glob.glob(os.path.join(DATA_DIR, "exp_cp_group_9_test_*.csv")))
df_taps = pd.read_csv(cp_files[0])
up_taps = df_taps[df_taps["y_c"] >= 0]
lo_taps = df_taps[df_taps["y_c"] < 0]

# Smooth theoretical NACA 0018 profile
xc = np.linspace(0.0, 1.0, 1000)
yc = 5.0 * 0.18 * (
    0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4
)

# =============================================================================
# 2. Plotting functions
# =============================================================================
def draw_naca_profile(ax):
    ax.plot(xc, yc, "-", color="#1f4e79", label="NACA 0018 profile")
    ax.plot(xc, -yc, "-", color="#1f4e79")
    ax.fill_between(xc, -yc, yc, color="#1f4e79", alpha=0.07)

    ax.scatter(up_taps["x_c"], up_taps["y_c"], color="#d62728", s=95, zorder=5,
               label=f"Extrados ({len(up_taps)})")
    ax.scatter(lo_taps["x_c"], lo_taps["y_c"], color="#ff7f0e", s=95, marker="s", zorder=5,
               label=f"Intrados ({len(lo_taps)})")

    ax.axvline(0.25, color="#2ca02c", ls=":", lw=2.5, label=r"Quarter-chord $c/4$")
    ax.axhline(0.0, color="#7D7D7D", ls=":", lw=1.2)

    ax.set_aspect("equal")
    ax.set_xlim(-0.04, 1.04)
    ax.set_ylim(-0.22, 0.24)
    ax.set_xlabel(r"$x/c$")
    ax.set_ylabel(r"$y/c$")
    ax.set_title(rf"Pressure taps location ($N = {len(df_taps)}$, $Z = 0.545\,$m)", pad=14)
    ax.legend(loc="upper right", frameon=True, ncol=2)


def draw_alpha_induced(ax):
    # Reduced experimental points (from the LLT Fourier series at Z = 0.545 m)
    ax.plot(exp_lo["AoA_deg"], exp_lo["alpha_i_deg"], "s-", color="#1f77b4",
            ms=11, mfc="white", mew=2.5, label=r"Exp. ($Re \approx 2.2 \times 10^5$)")
    ax.plot(exp_hi["AoA_deg"], exp_hi["alpha_i_deg"], "o-", color="#d62728",
            ms=11, label=r"Exp. ($Re \approx 6.8 \times 10^5$)")

    ax.set_xlabel(r"Geometric angle of attack $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Induced angle of attack $\alpha_i$ [$^\circ$]")
    ax.set_title(r"Evolution of $\alpha_i$", pad=14)
    ax.set_xlim(-0.5, 21.5)
    ax.set_ylim(-0.2, 5.2)
    ax.legend(loc="upper left", frameon=True)


# =============================================================================
# 3. Save figures (combined and individual)
# =============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(23, 9), constrained_layout=True)
draw_naca_profile(ax1)
draw_alpha_induced(ax2)
fig.savefig(os.path.join(OUT_FIG, "naca_and_alpha_i.pdf"), dpi=300)
plt.close(fig)

for fname, fn in [
    ("naca_taps.pdf", draw_naca_profile),
    ("alpha_induced.pdf", draw_alpha_induced),
]:
    f_s, a_s = plt.subplots(figsize=(12, 9), constrained_layout=True)
    fn(a_s)
    f_s.savefig(os.path.join(OUT_FIG, fname), dpi=300)
    plt.close(f_s)

print(f"Figures saved to {OUT_FIG}")