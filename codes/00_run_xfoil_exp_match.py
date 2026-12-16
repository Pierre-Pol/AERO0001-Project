"""
Generate XFOIL viscous polars and Cp(x/c) at the wind-tunnel Reynolds numbers (corrected):
  - Low speed  (~7.1 m/s):  Re = 2.16e5
  - High speed (~22.2 m/s): Re = 6.77e5

PS: The generated CSVs are saved inside extracted_data/xfoil_exp_match/,
so scripts 03..08 run immediately without needing to re-run XFOIL!
Run this script only if you want to regenerate or add extra Re/AoA cases.
"""

import os
import shutil
import subprocess
import numpy as np
import pandas as pd

KIT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(KIT_DIR, "extracted_data", "xfoil_exp_match")
os.makedirs(OUT_DIR, exist_ok=True)

# Pick xfoil executable automatically (Windows xfoil.exe or Linux xfoil)
XFOIL_WIN = os.path.join(KIT_DIR, "..", "XFOIL", "xfoil.exe")
if os.name == "nt" and os.path.exists(XFOIL_WIN):
    XFOIL_CMD = [XFOIL_WIN]
elif shutil.which("xvfb-run") and shutil.which("xfoil"):
    XFOIL_CMD = ["xvfb-run", "-a", "xfoil"]
else:
    XFOIL_CMD = ["xfoil"]
    
def load_cp_file(path):
    rows = []
    with open(path, "r") as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2:
                try:
                    rows.append([float(x) for x in parts])
                except ValueError:
                    continue
    return np.array(rows)


def run_xfoil(cmds):
    subprocess.run(XFOIL_CMD, input=cmds, text=True, capture_output=True, timeout=90, cwd=OUT_DIR)


def generate_polar(re_val, tag, ncrit):
    tmp = f"tmp_{tag}_n{int(ncrit)}.pol"
    tmp_path = os.path.join(OUT_DIR, tmp)
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    cmds = f"NACA 0018\nPANE\nOPER\nVISC {re_val:.0f}\nVPAR\nN {ncrit}\n\nPACC\n{tmp}\n\nITER 250\nASeq 0 25 0.5\nPACC\n\nQUIT\n"
    run_xfoil(cmds)

    rows = []
    started = False
    with open(tmp_path, "r") as f:
        for line in f:
            if "----" in line:
                started = True
                continue
            if started:
                parts = line.split()
                if len(parts) >= 7:
                    rows.append([float(x) for x in parts[:7]])
    os.remove(tmp_path)

    df = pd.DataFrame(rows, columns=["Alpha", "Cl", "Cd", "Cdp", "Cm", "Top_Xtr", "Bot_Xtr"])
    out_csv = os.path.join(OUT_DIR, f"xfoil_polar_re_{tag}_ncrit_{int(ncrit)}.csv")
    df.to_csv(out_csv, index=False)
    print(f"Saved {out_csv} ({len(df)} points)")


def generate_cp(re_val, tag, ncrit, alpha):
    tmp = f"tmp_{tag}_a{int(alpha)}.cp"
    tmp_path = os.path.join(OUT_DIR, tmp)
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    ramp = "ALFA 5\nALFA 10\nALFA 14\nALFA 17\n" if alpha >= 15 else ("ALFA 5\n" if alpha >= 8 else "")
    cmds = f"NACA 0018\nPANE\nOPER\nVISC {re_val:.0f}\nVPAR\nN {ncrit}\n\nITER 300\n{ramp}ALFA {alpha}\nCPWR {tmp}\n\nQUIT\n"
    run_xfoil(cmds)

    data = load_cp_file(tmp_path)
    os.remove(tmp_path)

    # XFOIL CPWR outputs either (x, Cp) or (x, y, Cp) depending on version
    x_col = data[:, 0]
    cp_col = data[:, -1]
    out_csv = os.path.join(OUT_DIR, f"xfoil_cp_re_{tag}_ncrit_{int(ncrit)}_alfa_{int(alpha)}.csv")
    pd.DataFrame({"x": x_col, "Cp": cp_col}).to_csv(out_csv, index=False)
    print(f"Saved {out_csv} ({len(x_col)} points)")


if __name__ == "__main__":
    for re_val, tag in [(2.16e5, "2.16e5"), (6.77e5, "6.77e5")]:
        for nc in [5.0, 7.0, 9.0]:
            generate_polar(re_val, tag, nc)
        for aoa in [0, 7, 10, 15, 20]:
            generate_cp(re_val, tag, 9.0, aoa)

    # Tuned values corresponding to corrected wind tunnel values (Re and alpha_eff)
    for re_val, tag, aeff in [(6.77e5, "6.77e5", 7.46), (6.77e5, "6.77e5", 16.51), (2.16e5, "2.16e5", 6.90)]:
        tmp = f"tmp_aeff_{tag}_{aeff:.2f}.cp"
        tmp_path = os.path.join(OUT_DIR, tmp)
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        ramp = "ALFA 4\nALFA 10\nALFA 14\n" if aeff > 12.0 else "ALFA 4\n"
        cmds = f"NACA 0018\nPANE\nOPER\nVISC {re_val:.0f}\nVPAR\nN 9\n\nITER 300\n{ramp}ALFA {aeff:.2f}\nCPWR {tmp}\n\nQUIT\n"
        run_xfoil(cmds)
        data = load_cp_file(tmp_path)
        os.remove(tmp_path)
        out_csv = os.path.join(OUT_DIR, f"xfoil_cp_re_{tag}_ncrit_9_aeff_{aeff:.2f}.csv")
        pd.DataFrame({"x": data[:, 0], "Cp": data[:, -1]}).to_csv(out_csv, index=False)
        print(f"Saved {out_csv} ({len(data)} points)")
