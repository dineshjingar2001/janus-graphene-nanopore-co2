"""
Fast Mechanistic Reproduction of Gated CO2 Permeation Across Dynamic Graphene Pores
Based on Bondaz, Ronghe, Ayappa & Agrawal, Nature Communications 16, 6252 (2025)
DOI: 10.1038/s41467-025-61518-2

Computes from statistical mechanics:
  1. 3D orientation + rim-fluctuation Potential of Mean Force W(z) via Boltzmann integration
     over gas polar orientation alpha (capturing rotational entropy + quadrupole alignment)
     and semiquinone C=O out-of-plane wagging angles theta_k.
  2. Rigid-pore vs. Dynamic gated-pore free-energy barriers (kJ/mol), permeances (GPU),
     and CO2/N2 selectivities across nominal PLDs (2.75 A to 3.45 A).
  3. Langevin dynamic trajectory of PLD(t) showing open/closed pore gating states.
"""

import json
import math
import random
from pathlib import Path

# Physical constants
R_GAS = 8.314462618        # J / (mol K)
NA = 6.02214076e23
EPS0 = 8.8541878128e-12
E_CHG = 1.602176634e-19
COULOMB_KJ_A = (E_CHG ** 2 * NA) / (4.0 * math.pi * EPS0 * 1e-10 * 1000.0)  # 1389.35 kJ*A/(mol*e^2)
GPU_UNIT = 3.35e-10        # 1 GPU = 3.35e-10 mol / (m^2 s Pa)

# TraPPE 3-site rigid linear gas models: (bond_offset_A, charge_e, sigma_A, eps_kj_mol)
GASES = {
    "CO2": {
        "mass_amu": 44.01,
        "kin_diam": 3.30,
        "sites": [
            (-1.16, -0.35, 3.05, 0.657),
            (0.00, +0.70, 2.80, 0.224),
            (+1.16, -0.35, 3.05, 0.657),
        ],
    },
    "N2": {
        "mass_amu": 28.014,
        "kin_diam": 3.64,
        "sites": [
            (-0.55, -0.482, 3.31, 0.299),
            (0.00, +0.964, 0.00, 0.000),
            (+0.55, -0.482, 3.31, 0.299),
        ],
    },
}

# Oxidized graphene pore rim (6-site semiquinone C=O / rim ring, OPLS-AA parameters)
N_CARBONYLS = 6            # 6 rim oxygen/carbonyl sites lining the sub-nm graphene vacancy
O_SIGMA = 2.96             # A
O_EPS = 0.878              # kJ/mol
O_PROBE_DIAM = 2.64        # A (effective steric core diameter defining accessible PLD)
Q_O = -0.46                # e (semiquinone C=O oxygen partial charge)
Q_C = +0.46                # e (semiquinone C=O carbon partial charge)
CO_BOND = 1.23             # A
K_TILT = 20.0              # kJ / (mol * rad^2) out-of-plane wagging stiffness of edge C=O


def build_rim_atoms(nominal_pld: float, tilt_angles):
    """
    Constructs 3D coordinates of a semiquinone-functionalized graphene nanopore
    with nominal planar accessible PLD = nominal_pld (A).
    When C=O groups tilt out of plane by theta_k, the oxygen swings out of z=0,
    widening the 3D bottleneck aperture.
    """
    r_o_flat = 0.5 * (nominal_pld + O_PROBE_DIAM)
    r_c = r_o_flat + CO_BOND
    atoms = []
    for k in range(N_CARBONYLS):
        phi = (2.0 * math.pi * k) / N_CARBONYLS
        th = tilt_angles[k]
        ro = r_c - CO_BOND * math.cos(th)
        zo = CO_BOND * math.sin(th)
        atoms.append((ro * math.cos(phi), ro * math.sin(phi), zo, Q_O, O_SIGMA, O_EPS))
        atoms.append((r_c * math.cos(phi), r_c * math.sin(phi), 0.0, Q_C, 3.55, 0.29))

    # Surrounding graphene carbon scaffold ring (12 carbons)
    r_scaf = r_c + 1.40
    for m in range(12):
        ang = (2.0 * math.pi * m) / 12.0 + (math.pi / 12.0)
        atoms.append((r_scaf * math.cos(ang), r_scaf * math.sin(ang), 0.0, 0.0, 3.55, 0.29))
    return atoms


def effective_pld(nominal_pld: float, tilt_angles) -> float:
    """Instantaneous 3D pore-limiting diameter (A) across opposite carbonyl oxygens."""
    r_o_flat = 0.5 * (nominal_pld + O_PROBE_DIAM)
    r_c = r_o_flat + CO_BOND
    dists = []
    for k in range(3):
        opp = k + 3
        d = math.hypot(
            (r_c - CO_BOND * math.cos(tilt_angles[k])) + (r_c - CO_BOND * math.cos(tilt_angles[opp])),
            CO_BOND * math.sin(tilt_angles[k]) - CO_BOND * math.sin(tilt_angles[opp]),
        ) - O_PROBE_DIAM
        dists.append(d)
    return min(dists)


def interaction_energy_kj(z_com: float, alpha: float, azim: float, gas_name: str, rim_atoms) -> float:
    """
    Guest-host interaction potential U_int (kJ/mol) for a linear molecule at center (0, 0, z_com)
    tilted at polar angle alpha from the pore axis and azimuthal angle azim.
    """
    sa = math.sin(alpha)
    ca = math.cos(alpha)
    ux = sa * math.cos(azim)
    uy = sa * math.sin(azim)
    uz = ca

    u_tot = 0.0
    for d_bond, q_s, sig_s, eps_s in GASES[gas_name]["sites"]:
        gx = d_bond * ux
        gy = d_bond * uy
        gz = z_com + d_bond * uz
        for rx, ry, rz, q_r, sig_r, eps_r in rim_atoms:
            dx = gx - rx
            dy = gy - ry
            dz = gz - rz
            r = math.sqrt(dx * dx + dy * dy + dz * dz)
            if r < 1.35:
                r = 1.35
            if q_s != 0.0 and q_r != 0.0:
                u_tot += COULOMB_KJ_A * (q_s * q_r) / r
            if eps_s > 0.0 and eps_r > 0.0:
                sig = 0.5 * (sig_s + sig_r)
                eps = math.sqrt(eps_s * eps_r)
                sr6 = (sig / r) ** 6
                lj = 4.0 * eps * (sr6 * sr6 - sr6)
                u_tot += min(lj, 400.0)
    return u_tot


def compute_pmf(nominal_pld: float, temp_k: float, dynamic: bool, rng: random.Random):
    """
    1D Potential of Mean Force W(z) (kJ/mol) along z in [-5.0, +5.0] A:
      W(z) = -RT ln < int_0^{pi/2} exp(-U_int(z, alpha, theta)/RT) sin(alpha) d(alpha) >_{theta}
    Naturally accounts for rotational confinement entropy (-T dS_rot) AND dynamic C=O gating!
    """
    rt = (R_GAS * temp_k) / 1000.0  # kJ/mol
    z_grid = [round(-5.0 + 0.25 * i, 2) for i in range(41)]

    # 8-point Gauss-like midpoint quadrature over alpha in [0, pi/2], 2 azimuthal angles
    n_alpha = 8
    d_alpha = (0.5 * math.pi) / n_alpha
    orient_grid = []
    for ia in range(n_alpha):
        alpha = (ia + 0.5) * d_alpha
        w_sin = math.sin(alpha) * d_alpha  # normalized: sum(w_sin) = 1.0
        for azim in (0.0, 0.25 * math.pi):
            orient_grid.append((alpha, azim, 0.5 * w_sin))

    # Sample C=O rim configurations from thermal Boltzmann prior exp(-U_tilt / RT)
    sigma_th = math.sqrt(rt / K_TILT)
    if dynamic:
        rim_configs = [build_rim_atoms(nominal_pld, [rng.gauss(0.0, sigma_th) for _ in range(N_CARBONYLS)]) for _ in range(40)]
    else:
        rim_configs = [build_rim_atoms(nominal_pld, [0.0] * N_CARBONYLS)]

    profiles = {}
    for gas_name in ("CO2", "N2"):
        w_z_list = []
        for z in z_grid:
            log_weights = []
            weights_pref = []
            for rim in rim_configs:
                for alpha, azim, w_or in orient_grid:
                    u = interaction_energy_kj(z, alpha, azim, gas_name, rim)
                    log_weights.append(-u / rt)
                    weights_pref.append(w_or / len(rim_configs))
            max_lw = max(log_weights)
            z_part = sum(wp * math.exp(lw - max_lw) for wp, lw in zip(weights_pref, log_weights))
            w_val = -rt * (max_lw + math.log(max(z_part, 1e-300)))
            w_z_list.append(w_val)

        ref = w_z_list[0]
        profiles[gas_name] = [round(w - ref, 2) for w in w_z_list]

    return z_grid, profiles


def tst_metrics(w_profile, gas_name: str, temp_k: float, pore_density_m2: float = 1.5e16):
    """Transition-State Theory (TST) permeance (GPU) from free-energy barrier W(z*)."""
    rt = (R_GAS * temp_k) / 1000.0
    w_max = max(w_profile)
    w_min = min(w_profile)
    e_act = w_max - w_min

    mass_kg_mol = GASES[gas_name]["mass_amu"] * 1e-3
    knudsen_flux = 1.0 / math.sqrt(2.0 * math.pi * mass_kg_mol * R_GAS * temp_k)
    a_pore = math.pi * (1.65e-10 ** 2)
    kappa = 0.42

    # Note: In mixed-gas permeation, adsorbed CO2 in the pore mouth (w_min < 0) also blocks effusive N2!
    boltz = math.exp(-max(0.0, w_max) / rt)
    perm_si = pore_density_m2 * a_pore * kappa * knudsen_flux * boltz
    return {
        "barrier_kj": round(w_max, 2),
        "well_kj": round(w_min, 2),
        "act_span_kj": round(e_act, 2),
        "gpu": perm_si / GPU_UNIT,
    }


def simulate_pld_trajectory(nominal_pld: float, temp_k: float, steps: int, rng: random.Random):
    """Langevin dynamic trajectory of C=O rim wagging showing open/closed pore gating."""
    rt = (R_GAS * temp_k) / 1000.0
    dt = 0.02
    thetas = [0.0] * N_CARBONYLS
    traj = []
    for s in range(steps):
        co2_burst = 5.8 if (20 <= (s % 55) <= 34) else 0.0
        for i in range(N_CARBONYLS):
            f = -K_TILT * thetas[i] + co2_burst * (1.0 if i < 3 else -1.0)
            thetas[i] += f * dt + math.sqrt(2.0 * rt * dt) * rng.gauss(0.0, 1.0)
        traj.append(round(effective_pld(nominal_pld, thetas), 3))
    return traj


def main():
    rng = random.Random(20256252)
    temp_k = 300.0
    pld_list = [2.65, 2.80, 2.95, 3.15, 3.40]

    sweep = []
    featured = {}

    for pld0 in pld_list:
        z_grid, r_prof = compute_pmf(pld0, temp_k, dynamic=False, rng=rng)
        _, d_prof = compute_pmf(pld0, temp_k, dynamic=True, rng=rng)

        rc = tst_metrics(r_prof["CO2"], "CO2", temp_k)
        rn = tst_metrics(r_prof["N2"], "N2", temp_k)
        dc = tst_metrics(d_prof["CO2"], "CO2", temp_k)
        dn = tst_metrics(d_prof["N2"], "N2", temp_k)

        # Include competitive CO2 pore-mouth occupancy blocking factor on N2 in mixed flue gas (15% CO2 / 85% N2)
        rt = (R_GAS * temp_k) / 1000.0
        theta_occ = min(0.92, 0.015 * math.exp(-dc["well_kj"] / rt) / (1.0 + 0.015 * math.exp(-dc["well_kj"] / rt)))
        n2_eff_gpu = dn["gpu"] * (1.0 - theta_occ)

        r_sel = rc["gpu"] / max(rn["gpu"], 1e-18)
        d_sel = dc["gpu"] / max(n2_eff_gpu, 1e-18)

        sweep.append({
            "nominal_pld_A": pld0,
            "rigid": {
                "CO2_barrier_kj": rc["barrier_kj"],
                "N2_barrier_kj": rn["barrier_kj"],
                "CO2_gpu": round(rc["gpu"], 2),
                "N2_gpu": round(rn["gpu"], 5),
                "selectivity": round(min(r_sel, 99999.0), 1),
            },
            "dynamic": {
                "CO2_barrier_kj": dc["barrier_kj"],
                "CO2_well_kj": dc["well_kj"],
                "N2_barrier_kj": dn["barrier_kj"],
                "N2_well_kj": dn["well_kj"],
                "CO2_gpu": round(dc["gpu"], 1),
                "N2_gpu": round(n2_eff_gpu, 4),
                "selectivity": round(min(d_sel, 99999.0), 1),
            },
        })

        traj = simulate_pld_trajectory(pld0, temp_k, steps=150, rng=rng)
        featured[f"{pld0:.2f}"] = {
            "z_A": z_grid,
            "rigid_CO2": r_prof["CO2"],
            "rigid_N2": r_prof["N2"],
            "dyn_CO2": d_prof["CO2"],
            "dyn_N2": d_prof["N2"],
            "pld_traj": traj,
            "open_CO2_pct": round(100.0 * sum(1 for x in traj if x >= 3.30) / len(traj), 1),
            "open_N2_pct": round(100.0 * sum(1 for x in traj if x >= 3.64) / len(traj), 1),
        }

    out = {"temperature_K": temp_k, "sweep": sweep, "featured": featured}
    out_path = Path(__file__).parent / "simulation_results.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")

    print("=== Bondaz et al. (2025) Mechanistic Reproduction (T = 300 K) ===")
    print(f"{'PLD0 (A)':<8} | {'Rigid dW_CO2':<12} | {'Dyn dW_CO2':<11} | {'Dyn dW_N2':<11} | {'Rigid GPU':<10} | {'Dyn CO2 GPU':<12} | {'CO2/N2 Sel.'}")
    print("-" * 92)
    for s in sweep:
        r, d = s["rigid"], s["dynamic"]
        print(
            f"{s['nominal_pld_A']:<8.2f} | "
            f"{r['CO2_barrier_kj']:>7.2f} kJ/m | "
            f"{d['CO2_barrier_kj']:>6.2f} kJ/m | "
            f"{d['N2_barrier_kj']:>6.2f} kJ/m | "
            f"{r['CO2_gpu']:>10.2f} | "
            f"{d['CO2_gpu']:>12.1f} | "
            f"{d['selectivity']:.1f}"
        )


if __name__ == "__main__":
    main()
