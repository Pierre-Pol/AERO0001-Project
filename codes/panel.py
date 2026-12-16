"""
Simple Hess-Smith 2D Panel Method helper for NACA0018.
Basic assembly of naca4DigitGenerator.py and panelBis.py
"""

import numpy as np


def generate_naca0018(n_panels=160, chord=1.0):
    """Generate clockwise (x, y) panel nodes for NACA0018 (TE -> lower -> LE -> upper -> TE)."""
    t = 0.18
    n_lower = n_panels // 2
    n_upper = n_panels - n_lower

    beta_l = np.linspace(np.pi, 0.0, n_lower + 1)
    x_l = 0.5 * chord * (1.0 - np.cos(beta_l))

    beta_u = np.linspace(0.0, np.pi, n_upper + 1)
    x_u = 0.5 * chord * (1.0 - np.cos(beta_u))

    def thickness(x):
        xc = x / chord
        return 10.0 * t * chord * (
            0.2969 * np.sqrt(xc)
            - 0.1260 * xc
            - 0.3537 * xc**2
            + 0.2843 * xc**3
            - 0.1015 * xc**4
        )

    y_l = -0.5 * thickness(x_l)
    y_u = +0.5 * thickness(x_u)

    x_nd = np.concatenate([x_l, x_u[1:-1]])
    y_nd = np.concatenate([y_l, y_u[1:-1]])
    return x_nd, y_nd


def build_panel_geometry(n_panels=160, chord=1.0):
    """Precompute panel midpoints, lengths, angles, and Hess-Smith influence matrices."""
    x_nd, y_nd = generate_naca0018(n_panels=n_panels, chord=chord)
    x_end = np.append(x_nd[1:], x_nd[0])
    y_end = np.append(y_nd[1:], y_nd[0])

    dx = x_end - x_nd
    dy = y_end - y_nd
    length = np.sqrt(dx**2 + dy**2)
    cos_t = dx / length
    sin_t = dy / length
    theta = np.arctan2(dy, dx)

    x_mid = 0.5 * (x_nd + x_end)
    y_mid = 0.5 * (y_nd + y_end)

    n = n_panels
    C = np.zeros((n, n))
    D = np.zeros((n, n))
    F = np.zeros((n, n))
    G = np.zeros((n, n))

    for i in range(n):
        for j in range(n):
            C[i, j] = np.sin(theta[i] - theta[j])
            D[i, j] = np.cos(theta[i] - theta[j])
            if i == j:
                F[i, j] = 0.0
                G[i, j] = -np.pi
            else:
                A_ij = -(x_mid[i] - x_nd[j]) * cos_t[j] - (y_mid[i] - y_nd[j]) * sin_t[j]
                B_ij = (x_mid[i] - x_nd[j])**2 + (y_mid[i] - y_nd[j])**2
                E_ij = (x_mid[i] - x_nd[j]) * sin_t[j] - (y_mid[i] - y_nd[j]) * cos_t[j]
                F[i, j] = np.log(1.0 + (length[j]**2 + 2.0 * A_ij * length[j]) / B_ij)
                G[i, j] = np.arctan2(E_ij * length[j], A_ij * length[j] + B_ij)

    # Assemble the constant (N+1) x (N+1) linear system matrix M
    M_tl = 0.5 * C * F - D * G
    M_tr = np.sum(0.5 * D * F + C * G, axis=1, keepdims=True)
    M_bl = (
        (0.5 * D[-1, :] * F[-1, :] + C[-1, :] * G[-1, :])
        + (0.5 * D[0, :] * F[0, :] + C[0, :] * G[0, :])
    ).reshape(1, n)
    M_br = -np.sum(M_tl[-1, :] + M_tl[0, :]).reshape(1, 1)
    M = (1.0 / (2.0 * np.pi)) * np.block([[M_tl, M_tr], [M_bl, M_br]])

    return {
        "n": n, "chord": chord,
        "x_nd": x_nd, "y_nd": y_nd,
        "x_mid": x_mid, "y_mid": y_mid,
        "l": length, "cos": cos_t, "sin": sin_t, "theta": theta,
        "C": C, "D": D, "F": F, "G": G, "M": M,
    }


def solve_panel(geom, aoa_deg, V_inf=1.0):
    """Solve Hess-Smith panel method for a given AoA [deg]. Returns x_mid/c, y_mid/c, Cp, Cl_KJ, Cl_Cp, Cd_Cp."""
    alpha = np.deg2rad(aoa_deg)
    n = geom["n"]
    theta = geom["theta"]

    # Right-hand side vector (tangency on N panels + Kutta condition at TE)
    rhs = np.zeros(n + 1)
    rhs[:-1] = V_inf * np.sin(theta - alpha)
    rhs[-1] = V_inf * (np.cos(theta[0] - alpha) + np.cos(theta[-1] - alpha))

    sol = np.linalg.solve(geom["M"], rhs)
    q = sol[:-1]
    gamma = sol[-1]

    # Tangential velocity and pressure coefficient Cp on each panel
    C, D, F, G = geom["C"], geom["D"], geom["F"], geom["G"]
    V_t = (
        V_inf * np.cos(theta - alpha)
        - (0.5 * D * F + C * G) @ q / (2.0 * np.pi)
        + gamma / (2.0 * np.pi) * np.sum(0.5 * C * F - D * G, axis=1)
    )
    cp = 1.0 - (V_t / V_inf)**2

    # Lift from Kutta-Joukowski theorem
    cl_kj = 2.0 * gamma * np.sum(geom["l"]) / (geom["chord"] * V_inf)

    # Lift, drag, and quarter-chord pitching moment (nose-up positive) from Cp integration
    nx_out = -geom["sin"]
    ny_out = geom["cos"]
    dFx = -cp * nx_out * geom["l"]
    dFy = -cp * ny_out * geom["l"]
    cx = np.sum(dFx) / geom["chord"]
    cy = np.sum(dFy) / geom["chord"]
    cl_cp = cy * np.cos(alpha) - cx * np.sin(alpha)
    cd_cp = cx * np.cos(alpha) + cy * np.sin(alpha)
    cm_c4 = np.sum(-(geom["x_mid"] - 0.25 * geom["chord"]) * dFy + geom["y_mid"] * dFx) / (geom["chord"] ** 2)

    return {
        "x_c": geom["x_mid"] / geom["chord"],
        "y_c": geom["y_mid"] / geom["chord"],
        "cp": cp,
        "cl_kj": cl_kj,
        "cl_cp": cl_cp,
        "cd_cp": cd_cp,
        "cm_c4": cm_c4,
    }
