"""
Wind Tunnel Data Extraction & Corrections
Applies:
  1. Solid blockage correction: eps_sb = K1 * V_B / S^(3/2) (K1 = 0.52, TS2 = 2.5 x 1.8 m^2)
  2. 3D LLT downwash reduction: alpha_eff = alpha - alpha_i (AR_eff = 4.8)

Saves to extracted_data/:
  - wind_tunnel_summary.csv
  - exp_cp_<filename>.csv (for each test)
  - wind_tunnel_wake_summary.csv
  - exp_wake_profile.csv
"""

import os
import re
import glob
import numpy as np
import pandas as pd

# --- Paths ---
KIT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(KIT_DIR, "..", "group_9")
OUT_DATA = os.path.join(KIT_DIR, "extracted_data")
XFOIL_MATCH_DIR = os.path.join(OUT_DATA, "xfoil_exp_match")
os.makedirs(OUT_DATA, exist_ok=True)

# --- Wing & Wind Tunnel Constants ---
CHORD = 0.45           # Wing chord c [m]
SPAN = 1.08            # Wing span b [m]
S_TS2 = 2.5 * 1.8      # TS2 cross-section area [m^2]
K1 = 0.52              # Solid blockage factor (vertical model)
RHO = 1.225            # Air density [kg/m^3]
NU = 1.81e-5 / RHO     # Kinematic viscosity [m^2/s]

# =============================================================================
# 1. Solid Blockage Correction
# =============================================================================
xc = np.linspace(0.0, 1.0, 5000)
yt = 5.0 * 0.18 * CHORD * (
    0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4
)
V_body = (2.0 * np.trapezoid(yt, xc * CHORD)) * SPAN
eps_sb = K1 * V_body / (S_TS2 ** 1.5)

print(f"Solid blockage: V_B = {V_body:.5f} m^3 -> eps_sb = {eps_sb*100:.3f}%")

# =============================================================================
# 2. 3D LLT Downwash Parameters (Exact Fourier Series at z0 = 0.545 m)
# =============================================================================
Z_TAPS = 0.545                 # Pressure-tap spanwise station [m]
AR_EFF = (2.0 * SPAN) / CHORD  # End-plate mirror image -> b_eff = 2.16 m

# 2D viscous lift slope a0 from high-Re XFOIL polar
df_xf_hi = pd.read_csv(os.path.join(XFOIL_MATCH_DIR, "xfoil_polar_re_6.77e5_ncrit_9.csv"))
lin_xf = df_xf_hi[df_xf_hi["Alpha"] <= 8.0]
a0 = np.polyfit(np.deg2rad(lin_xf["Alpha"]), lin_xf["Cl"], 1)[0]

N_MODES = 30
n_odd = 2 * np.arange(1, N_MODES + 1) - 1
theta = np.linspace(np.pi / (2 * N_MODES), np.pi / 2, N_MODES)
mu = a0 / (4.0 * AR_EFF)
M = np.sin(np.outer(theta, n_odd)) * (np.sin(theta)[:, None] + mu * n_odd[None, :])
A_per_rad = np.linalg.solve(M, mu * np.sin(theta))

# Wasted drag ratio (lecture formula)
A_ratio = A_per_rad / A_per_rad[0]
DELTA = np.sum(n_odd[1:] * (A_ratio[1:] ** 2))

theta0 = np.arccos(-Z_TAPS / SPAN)  # Since b_eff / 2 = SPAN = 1.08 m
K_LOCAL_LLT = np.sum(n_odd * A_ratio * (np.sin(n_odd * theta0) / np.sin(theta0)))
K_CL_LOCAL = np.sum(A_ratio * np.sin(n_odd * theta0))

print(f"LLT parameters: AR_eff = {AR_EFF:.1f}, delta = {DELTA:.4f}, theta0 = {np.rad2deg(theta0):.1f} deg, K_local = {K_LOCAL_LLT:.4f}")

# =============================================================================
# 3. Extract & Correct Pressure Tap Data
# =============================================================================
summary_rows = []

for filepath in sorted(glob.glob(os.path.join(DATA_DIR, "group_9_test_*.dat"))):
    fname = os.path.basename(filepath)
    with open(filepath, "r") as f:
        header = f.readline().strip()

    aoa_deg = float(re.search(r"AoA:\s*([-\d.]+)", header).group(1))
    U_uncorr = float(re.search(r"Uinf:\s*([-\d.]+)", header).group(1))
    U_corr = U_uncorr * (1.0 + eps_sb)
    Re_corr = U_corr * CHORD / NU
    q_inf = 0.5 * RHO * U_corr**2

    raw = np.loadtxt(filepath, comments="#")
    x, y, p_avg = raw[:, 0], raw[:, 1], raw[:, 2]
    cp = p_avg / q_inf

    # Save individual Cp(x/c) CSV
    cp_csv = f"exp_cp_{fname.replace('.dat', '.csv')}"
    pd.DataFrame({"x_c": x / CHORD, "y_c": y / CHORD, "p_avg_Pa": p_avg, "Cp": cp}).to_csv(
        os.path.join(OUT_DATA, cp_csv), index=False
    )

    # Closed CCW contour integration (closing at TE = (c, 0))
    cp_te = 0.5 * (cp[0] + cp[-1])
    x_loop = np.concatenate([[CHORD], x, [CHORD]])
    y_loop = np.concatenate([[0.0], y, [0.0]])
    cp_loop = np.concatenate([[cp_te], cp, [cp_te]])

    dx, dy = np.diff(x_loop), np.diff(y_loop)
    xm = 0.5 * (x_loop[:-1] + x_loop[1:])
    ym = 0.5 * (y_loop[:-1] + y_loop[1:])
    cpm = 0.5 * (cp_loop[:-1] + cp_loop[1:])

    dFx, dFy = -cpm * dy, +cpm * dx
    Cn, Ca = np.sum(dFy) / CHORD, np.sum(dFx) / CHORD

    alpha = np.deg2rad(aoa_deg)
    Cl = Cn * np.cos(alpha) - Ca * np.sin(alpha)
    Cdp = Cn * np.sin(alpha) + Ca * np.cos(alpha)
    Cm_c4 = np.sum(-(xm - 0.25 * CHORD) * dFy + ym * dFx) / (CHORD ** 2)

    # 3D LLT downwash reduction (exact Fourier series at z0 = 0.545 m)
    #alpha_i_rad = ( Cl / (np.pi * AR_EFF) ) * K_LOCAL_LLT
    alpha_i_rad = ( Cl / (4 * AR_EFF * K_CL_LOCAL) ) * K_LOCAL_LLT
    alpha_i_deg = np.rad2deg(alpha_i_rad)
    alpha_eff_deg = aoa_deg - alpha_i_deg
    cdi_llt = (Cl**2 / (np.pi * AR_EFF)) * (1.0 + DELTA)

    summary_rows.append({
        "file": fname,
        "regime": "Low Re (~2.16e5)" if U_uncorr < 15.0 else "High Re (~6.77e5)",
        "AoA_deg": aoa_deg,
        "alpha_i_deg": round(alpha_i_deg, 2),
        "alpha_eff_deg": round(alpha_eff_deg, 2),
        "U_uncorr_ms": round(U_uncorr, 3),
        "U_corr_ms": round(U_corr, 3),
        "Re_corr": round(Re_corr, 0),
        "Cl": round(Cl, 4),
        "Cdp": round(Cdp, 4),
        "Cm_c4": round(Cm_c4, 4),
        "CD_i_LLT": round(cdi_llt, 5),
        "Cp_min": round(float(cp.min()), 4),
        "Cp_max": round(float(cp.max()), 4),
    })

df_exp = pd.DataFrame(summary_rows)
df_exp.to_csv(os.path.join(OUT_DATA, "wind_tunnel_summary.csv"), index=False)
print("\n=== EXTRACTED WIND TUNNEL SUMMARY ===")
print(df_exp[["file", "AoA_deg", "alpha_eff_deg", "U_corr_ms", "Re_corr", "Cl", "Cdp", "Cm_c4"]].to_string(index=False))

# =============================================================================
# 4. Extract Cobra Probe Wake Profile & Total Drag
# =============================================================================
wake_raw = np.loadtxt(os.path.join(DATA_DIR, "group_9_wake.dat"), comments="#")
idx = np.argsort(wake_raw[:, 0])
y_w, u_w = wake_raw[idx, 0], wake_raw[idx, 1]

U_wake_inf = np.mean(u_w[np.abs(y_w) >= 0.03])
Re_wake = U_wake_inf * CHORD / NU
u_ratio = u_w / U_wake_inf
Cd_wake = (2.0 / CHORD) * np.trapezoid(u_ratio * (1.0 - u_ratio), y_w)

pd.DataFrame([{
    "AoA_deg": 0.0, "U_wake_inf_ms": round(U_wake_inf, 3), "Re_wake": round(Re_wake, 0),
    "Cd_wake": round(Cd_wake, 5), "eps_sb": round(eps_sb, 5), "AR_eff": AR_EFF,
}]).to_csv(os.path.join(OUT_DATA, "wind_tunnel_wake_summary.csv"), index=False)

pd.DataFrame({"y_m": y_w, "u_ms": u_w, "u_ratio": u_ratio}).to_csv(
    os.path.join(OUT_DATA, "exp_wake_profile.csv"), index=False
)
print(f"\nCobra Wake (alpha = 0 deg): U_inf = {U_wake_inf:.2f} m/s, Cd_wake = {Cd_wake:.5f}")