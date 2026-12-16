"""
Boundary Layer & Transition.
Clean curves only (no annotations, no shaded bands), adapted for large projector-ready slide_params:
  - Left panel:  XFOIL transition location x_tr/c vs alpha_eff across Ncrit = [5, 7, 9, 11, 13]
                 at fixed Re = 3.0e5 (upper surface Top_Xtr + lower surface Bot_Xtr reference).
  - Right panel: Ncrit sensitivity Cp(x/c) at alpha = 5 deg (Re = 3.0e5).
  - Bonus:       3-alpha Ncrit Cp overview (alpha = 5, 12, 22 deg).
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm

# --- Paths ---
KIT_DIR = os.path.dirname(os.path.abspath(__file__))
CP_DIR = os.path.join(KIT_DIR, "..", "XFOIL", "xfoilCpResults")
POLAR_DIR = os.path.join(KIT_DIR, "..", "XFOIL", "xfoilResults")
OUT_DATA = os.path.join(KIT_DIR, "extracted_data")
OUT_FIG = os.path.join(KIT_DIR, "figures")
os.makedirs(OUT_DATA, exist_ok=True)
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

RE_STR = "3.0e+05"
NCRITS = [5.0, 7.0, 9.0, 11.0, 13.0]
COLORS = cm.coolwarm(np.linspace(0.05, 0.95, len(NCRITS)))


def load_polar_with_xtr(polar_file):
    """Parse XFOIL .polar directly so Top_Xtr and Bot_Xtr are read accurately."""
    rows = []
    started = False
    with open(polar_file, "r") as f:
        for line in f:
            if "----" in line:
                started = True
                continue
            if started:
                parts = line.split()
                if len(parts) >= 7:
                    rows.append([float(x) for x in parts[:7]])
    return pd.DataFrame(rows, columns=["Alpha", "Cl", "Cd", "Cdp", "Cm", "Top_Xtr", "Bot_Xtr"])


# Load full transition curves across alpha = 0 .. 20 deg for each Ncrit
polar_dfs = {}
all_xtr = []
for nc in NCRITS:
    pf = os.path.join(POLAR_DIR, f"naca0018_re_{RE_STR}_ncrit_{nc:.1f}.polar")
    df_p = load_polar_with_xtr(pf)
    polar_dfs[nc] = df_p
    sub = df_p[df_p["Alpha"] <= 20.0][["Alpha", "Top_Xtr", "Bot_Xtr"]].copy()
    sub["Ncrit"] = nc
    all_xtr.append(sub)

pd.concat(all_xtr, ignore_index=True).to_csv(os.path.join(OUT_DATA, "xfoil_transition_curves.csv"), index=False)


# =============================================================================
# Plotting Functions (Curves Only)
# =============================================================================
def draw_xtr_vs_alpha(ax):
    for color, nc in zip(COLORS, NCRITS):
        df = polar_dfs[nc]
        df = df[df["Alpha"] <= 18.0]
        ax.plot(df["Alpha"], df["Top_Xtr"], color=color,
                label=rf"$N_{{\mathrm{{crit}}}} = {nc:.0f}$ (upper)")

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Transition location, $x_{\mathrm{tr}}/c$")
    ax.set_title(r"Transition location, $x_{\mathrm{tr}}/c(\alpha)$ ($Re = 3.0\times 10^5$)", pad=14)
    ax.set_xlim(0, 18.0)
    ax.set_ylim(0, 1.05)
    ax.legend(loc="center right", frameon=True)


def draw_ncrit_cp_alfa5(ax):
    for color, nc in zip(COLORS, NCRITS):
        df = pd.read_csv(os.path.join(CP_DIR, f"naca0018_re_{RE_STR}_ncrit_{nc:.1f}_alfa_5.0.csv"))
        xtr = polar_dfs[nc].loc[polar_dfs[nc]["Alpha"] == 5.0, "Top_Xtr"].iloc[0]
        ax.plot(df["x"], df["Cp"], color=color,
                label=rf"$N_{{\mathrm{{crit}}}}={nc:.0f}$ ($x_{{\mathrm{{tr}}}}/c={xtr:.2f}$)")

    ax.invert_yaxis()
    ax.set_xlabel(r"Chordwise position, $x/c$")
    ax.set_ylabel(r"Pressure coefficient, $c_p$")
    ax.set_title(r"$N_{\mathrm{crit}}$ effect on $C_p(x/c)$ ($\alpha = 5^\circ$, $Re = 3.0\times 10^5$)", pad=14)
    ax.set_xlim(-0.02, 1.02)
    ax.legend(loc="lower right", frameon=True)


# =============================================================================
# Save Combined, Standalone & Bonus 3-Alpha Figures
# =============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(23, 9), constrained_layout=True)
draw_xtr_vs_alpha(ax1)
draw_ncrit_cp_alfa5(ax2)
fig.savefig(os.path.join(OUT_FIG, "boundary_layer_transition.pdf"), dpi=300)
plt.close(fig)

for fname, fn in [
    ("xtr_vs_alpha.pdf", draw_xtr_vs_alpha),
    ("ncrit_cp_lsb.pdf", draw_ncrit_cp_alfa5),
]:
    f_s, a_s = plt.subplots(figsize=(12, 9), constrained_layout=True)
    fn(a_s)
    f_s.savefig(os.path.join(OUT_FIG, fname), dpi=300)
    plt.close(f_s)


fig3, axes3 = plt.subplots(1, 3, figsize=(32, 9.5), constrained_layout=True)
for ax, a in zip(axes3, [5.0, 12.0, 22.0]):
    for color, nc in zip(COLORS, NCRITS):
        df = pd.read_csv(os.path.join(CP_DIR, f"naca0018_re_{RE_STR}_ncrit_{nc:.1f}_alfa_{a:.1f}.csv"))
        ax.plot(df["x"], df["Cp"], color=color, label=rf"$N_{{\mathrm{{crit}}}} = {nc:.0f}$")
    ax.invert_yaxis()
    ax.set_xlabel(r"Chordwise position, $x/c$")
    ax.set_title(rf"$C_p(x/c)$ at $\alpha = {a:.0f}^\circ$ ($Re = 3.0\times 10^5$)", pad=14)
    ax.set_xlim(-0.02, 1.02)
    ax.legend(loc="lower right", frameon=True)
axes3[0].set_ylabel(r"Pressure coefficient, $C_p$")
fig3.savefig(os.path.join(OUT_FIG, "ncrit_cp_3alphas.pdf"), dpi=300)
plt.close(fig3)

print(f"Saved clean Slide 4 figures to {OUT_FIG}")