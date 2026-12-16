"""
Reynolds Number Influence (XFOIL Only).
Compares four Reynolds numbers at fixed Ncrit = 9.0 across 3 clean diagrams:
  1) Lift curve cl(alpha)   — higher Re increases cl,max and delays stall
  2) Drag curve cd(alpha)   — higher Re lowers skin-friction & total drag
  3) Drag polar (cl vs cd)  — higher Re shifts polar leftward and upward
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm

# --- Paths ---
KIT_DIR = os.path.dirname(os.path.abspath(__file__))
POLAR_DIR = os.path.join(KIT_DIR, "..", "XFOIL", "xfoilResults")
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
# 1. Load Four XFOIL Polars at Fixed Ncrit = 9.0
# =============================================================================
NCRIT = 9.0
RE_LIST = [
    ("1.5e+05", r"$Re = 1.5 \times 10^5$"),
    ("3.0e+05", r"$Re = 3.0 \times 10^5$"),
    ("4.5e+05", r"$Re = 4.5 \times 10^5$"),
    ("6.0e+05", r"$Re = 6.0 \times 10^5$"),
]
COLORS = [
    "#1f77b4",  
    "#2ca02c",  
    "#ff7f0e", 
    "#d62728",  
]


def load_polar(polar_file):
    """Parse XFOIL .polar directly."""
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


polars = []
for re_str, re_label in RE_LIST:
    pf = os.path.join(POLAR_DIR, f"naca0018_re_{re_str}_ncrit_{NCRIT:.1f}.polar")
    df_p = load_polar(pf)
    df_p = df_p[(df_p["Alpha"] >= 0.0) & (df_p["Alpha"] <= 25.0)].copy()
    polars.append((re_label, df_p))


# =============================================================================
# 2. Plotting Functions (Curves Only, No Annotations)
# =============================================================================
def draw_cl(ax):
    for color, (label, df) in zip(COLORS, polars):
        ax.plot(df["Alpha"], df["Cl"], "-", color=color, label=label)

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Lift coefficient, $c_l$")
    ax.set_title(r"Lift curve, $c_l(\alpha)$ ($N_{\mathrm{crit}} = 9$)", pad=14)
    ax.set_xlim(-0.5, 25.5)
    ax.set_ylim(-0.05, 1.55)
    ax.legend(loc="lower right", frameon=True)


def draw_cd(ax):
    for color, (label, df) in zip(COLORS, polars):
        ax.plot(df["Alpha"], df["Cd"], "-", color=color, label=label)

    ax.set_xlabel(r"Angle of attack, $\alpha$ [$^\circ$]")
    ax.set_ylabel(r"Drag coefficient, $c_d$")
    ax.set_title(r"Drag curve, $c_d(\alpha)$ ($N_{\mathrm{crit}} = 9$)", pad=14)
    ax.set_xlim(-0.5, 25.5)
    ax.set_ylim(0.0, 0.25)
    ax.legend(loc="upper left", frameon=True)


def draw_polar(ax):
    for color, (label, df) in zip(COLORS, polars):
        ax.plot(df["Cd"], df["Cl"], "-", color=color, label=label)

    ax.set_xlabel(r"Drag coefficient, $c_d$")
    ax.set_ylabel(r"Lift coefficient, $c_l$")
    ax.set_title(r"Drag polar, $c_l(c_d)$ ($N_{\mathrm{crit}} = 9$)", pad=14)
    ax.set_xlim(0.0, 0.25)
    ax.set_ylim(-0.05, 1.55)
    ax.legend(loc="lower right", frameon=True)


# =============================================================================
# 3. Save Combined 3-Panel Figure & Standalone (12x9) Figures
# =============================================================================
fig, axes = plt.subplots(1, 3, figsize=(32, 9.5), constrained_layout=True)
draw_cl(axes[0])
draw_cd(axes[1])
draw_polar(axes[2])
fig.savefig(os.path.join(OUT_FIG, "reynolds_influence.pdf"), dpi=300)
plt.close(fig)

for fname, fn in [
    ("re_cl.pdf", draw_cl),
    ("re_cd.pdf", draw_cd),
    ("re_drag_polar.pdf", draw_polar),
]:
    f_s, a_s = plt.subplots(figsize=(12, 9), constrained_layout=True)
    fn(a_s)
    f_s.savefig(os.path.join(OUT_FIG, fname), dpi=300)
    plt.close(f_s)

print(f"Saved clean Slide 7 figures to {OUT_FIG}")