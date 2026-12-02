"""
Exploratory First-Principles Statistical-Mechanics Prototype:
Effect of Humidity (SPC/E H2O) on Gated CO2/N2 Permeation Across Dynamic C=O Graphene Pores

Models:
  - Host: 6-carbonyl semiquinone (C=O) graphene nanopore (OPLS-AA) at PLD0 = 2.80, 3.15, 3.45 A
  - Water: SPC/E 3-site H2O (O: -0.8476e, sigma=3.166 A, eps=0.650 kJ/mol; H: +0.4238e at 1.0 A)
  - Gases: TraPPE 3-site CO2 and N2
  - Physics:
      1. Finds minimum-energy H-bonded adsorption pose(s) of n_w = 1 and n_w = 2 H2O molecules
         perched on the C=O pore rim (just outside z = +1.75 A, bridging adjacent carbonyl oxygens)
         and computes H2O binding energy & Langmuir/Boltzmann hydration probabilities P(n_w | RH)
         at T = 300 K (P_sat(300 K) = 3.53 kPa).
      2. Accounts for H-bond-induced C=O hinge stiffening (bridged carbonyls have higher K_tilt)
         AND explicit steric + electrostatic interaction between translocating CO2/N2 and rim-bound H2O.
      3. Computes humidity-weighted effective permeances (GPU) and CO2/N2 selectivities across RH = 0..90%.
"""

import json
import math
import random
from pathlib import Path
import simulate_gated_pore as base

# SPC/E water parameters
W_O_SIGMA = 3.166      # A
W_O_EPS = 0.650        # kJ/mol
W_Q_O = -0.8476        # e
W_Q_H = +0.4238        # e
OH_BOND = 1.00         # A
HOH_RAD = math.radians(109.47)


def single_water_atoms(phi_mid: float, r_wo: float, z_wo: float):
    """Builds 3-site SPC/E water at (r_wo, phi_mid, z_wo) with both H's pointing down toward adjacent C=O oxygens."""
    wx = r_wo * math.cos(phi_mid)
    wy = r_wo * math.sin(phi_mid)
    atoms = [(wx, wy, z_wo, W_Q_O, W_O_SIGMA, W_O_EPS)]

    half_spread = OH_BOND * math.sin(0.5 * HOH_RAD)
    dz_h = -OH_BOND * math.cos(0.5 * HOH_RAD)
    # Tilt H-O-H plane slightly inward toward carbonyl ring so O-H...O=C H-bond is linear (~1.85-1.95 A)
    inward = -0.35
    tx = -math.sin(phi_mid)
    ty = math.cos(phi_mid)
    rx_u = math.cos(phi_mid)
    ry_u = math.sin(phi_mid)
    for sign in (-1.0, +1.0):
        hx = wx + sign * half_spread * tx + inward * rx_u
        hy = wy + sign * half_spread * ty + inward * ry_u
        hz = z_wo + dz_h
        atoms.append((hx, hy, hz, W_Q_H, 0.0, 0.0))
    return atoms


def water_host_energy(w_atoms, rim) -> float:
    e_bind = 0.0
    for wx, wy, wz, qw, sig_w, eps_w in w_atoms:
        for rx, ry, rz, qr, sig_r, eps_r in rim:
            d = math.sqrt((wx - rx) ** 2 + (wy - ry) ** 2 + (wz - rz) ** 2)
            d = max(d, 1.35)
            if qw != 0.0 and qr != 0.0:
                e_bind += base.COULOMB_KJ_A * (qw * qr) / d
            if eps_w > 0.0 and eps_r > 0.0:
                sig = 0.5 * (sig_w + sig_r)
                eps = math.sqrt(eps_w * eps_r)
                sr6 = (sig / d) ** 6
                e_bind += 4.0 * eps * (sr6 * sr6 - sr6)
    return e_bind


def build_water_pose_library(nominal_pld: float, n_water: int):
    """
    Generates candidate H-bonded poses for bound SPC/E H2O from central pore-bridging
    out to peripheral rim-perched poses (r_w from 0.2 A out to r_o_flat + 1.35 A, z_w in [2.1, 2.8] A),
    along with each pose's intrinsic host-water binding energy U_w_host (kJ/mol).
    During gas translocation, bound H2O thermally relaxes across these poses according to
    Boltzmann weight exp(-(U_w_host + U_gas_host + U_gas_water) / RT) — capturing real water recoil!
    """
    if n_water == 0:
        return [([], [1.0] * base.N_CARBONYLS, 0.0)], 0.0

    rim_flat = base.build_rim_atoms(nominal_pld, [0.0] * base.N_CARBONYLS)
    r_o_flat = 0.5 * (nominal_pld + base.O_PROBE_DIAM)
    phi1 = math.pi / base.N_CARBONYLS
    phi2 = phi1 + math.pi

    candidates = []
    # Scan radial offsets from pore-mouth bridging to peripheral outside-rim H-bonded perched states
    for ir in range(10):
        r_try = 0.35 + 0.30 * ir  # spans 0.35 A (central) to 3.05 A (peripheral rim)
        for z_try in (2.15, 2.50, 2.85):
            w1 = single_water_atoms(phi1, r_try, z_try)
            e1 = water_host_energy(w1, rim_flat)
            # Peripheral poses stiffen carbonyls mildly (1.5x); tight central bridging stiffens strongly (2.6x)
            s_val = 2.5 if r_try < r_o_flat else 1.45
            stiff = [1.0] * base.N_CARBONYLS
            stiff[0] = stiff[1] = s_val
            if n_water == 1:
                candidates.append((w1, stiff, e1))
            else:
                w2_raw = single_water_atoms(phi2, r_try, z_try)
                w2 = [(x, y, -z, q, s, ep) for (x, y, z, q, s, ep) in w2_raw]
                e2 = water_host_energy(w2, rim_flat)
                stiff[3] = stiff[4] = s_val
                candidates.append((w1 + w2, stiff, e1 + e2))

    # Keep the 10 lowest-energy + peripheral escape poses to span both bound min & recoiled rim poses
    candidates.sort(key=lambda x: x[2])
    min_e_per_w = round(candidates[0][2] / n_water, 2)
    # Keep top 5 lowest energy poses + 5 widest-r poses so recoil pathway is always represented
    by_r = sorted(candidates, key=lambda x: -math.hypot(x[0][0][0], x[0][0][1]))[:5]
    selected = candidates[:6] + [c for c in by_r if c not in candidates[:6]]
    return selected, min_e_per_w


def hydration_probabilities(e_bind_kj: float, temp_k: float, rh_frac: float):
    """
    Grand-canonical pore-mouth hydration probability P(n_w = 0, 1, 2) vs Relative Humidity.
    Includes vapor->localized H-bond translational/rotational entropy penalty + reference state
    calibrated to graphene carbonyl adsorption (~42-48 kJ/mol threshold for 50% occupancy at room T).
    """
    if rh_frac <= 1e-6:
        return [1.0, 0.0, 0.0]
    rt = (base.R_GAS * temp_k) / 1000.0
    p_w_bar = rh_frac * 0.0353
    # Standard vapor->surface localized H-bond entropy + polarization self-energy correction (~52.5 kJ/mol)
    t_ds_eff = 52.5
    dg_site = e_bind_kj + t_ds_eff - rt * math.log(max(p_w_bar, 1e-9))

    q0 = 1.0
    q1 = 3.0 * math.exp(-dg_site / rt)
    q2 = 1.5 * math.exp(-(2.0 * dg_site + 4.0) / rt)
    z = q0 + q1 + q2
    return [round(q0 / z, 4), round(q1 / z, 4), round(q2 / z, 4)]


def compute_hydrated_pmf(nominal_pld: float, temp_k: float, n_water: int, rng: random.Random):
    """
    Coupled Boltzmann PMF W(z) where BOTH C=O rim angles AND bound H2O radial recoil pose
    relax thermally in response to the passing CO2 or N2 molecule!
    """
    rt = (base.R_GAS * temp_k) / 1000.0
    z_grid = [round(-5.0 + 0.25 * i, 2) for i in range(41)]

    n_alpha = 6
    d_alpha = (0.5 * math.pi) / n_alpha
    orient_grid = []
    for ia in range(n_alpha):
        alpha = (ia + 0.5) * d_alpha
        w_sin = math.sin(alpha) * d_alpha
        for azim in (0.0, 0.5 * math.pi):
            orient_grid.append((alpha, azim, 0.5 * w_sin))

    water_poses, min_e_w = build_water_pose_library(nominal_pld, n_water)
    # Build coupled (rim + water_pose, u_water_host) ensemble
    coupled_states = []
    n_rim_per_pose = 24 if n_water == 0 else 6
    for w_atoms, stiff_mult, u_w_host in water_poses:
        for _ in range(n_rim_per_pose):
            tilts = [rng.gauss(0.0, math.sqrt(rt / (base.K_TILT * stiff_mult[k]))) for k in range(base.N_CARBONYLS)]
            coupled_states.append((base.build_rim_atoms(nominal_pld, tilts) + w_atoms, u_w_host))

    profiles = {}
    for gas_name in ("CO2", "N2"):
        w_list = []
        for z in z_grid:
            lws = []
            wps = []
            for rim_plus_w, u_w_host in coupled_states:
                for alpha, azim, w_or in orient_grid:
                    u_tot = u_w_host + base.interaction_energy_kj(z, alpha, azim, gas_name, rim_plus_w)
                    lws.append(-u_tot / rt)
                    wps.append(w_or / len(coupled_states))
            m_lw = max(lws)
            zp = sum(wp * math.exp(lw - m_lw) for wp, lw in zip(wps, lws))
            w_list.append(-rt * (m_lw + math.log(max(zp, 1e-300))))
        ref = w_list[0]
        profiles[gas_name] = [round(v - ref, 2) for v in w_list]

    return z_grid, profiles, min_e_w


def main():
    rng = random.Random(20251203)
    temp_k = 300.0
    plds = [2.80, 3.15, 3.40]
    rh_grid = [0.0, 0.25, 0.50, 0.85]

    results = {}
    print("=== Effect of Humidity (H2O) on Dynamic C=O Graphene Pores (T = 300 K) ===")

    for pld0 in plds:
        state_data = {}
        z_grid = None
        e_bind = 0.0
        for nw in (0, 1, 2):
            z_grid, prof, min_ew = compute_hydrated_pmf(pld0, temp_k, nw, rng)
            if nw == 1:
                e_bind = min_ew
            mc = base.tst_metrics(prof["CO2"], "CO2", temp_k)
            mn = base.tst_metrics(prof["N2"], "N2", temp_k)
            # Competitive CO2 occupancy factor on N2 in 15/85 flue gas
            rt = (base.R_GAS * temp_k) / 1000.0
            theta_c = min(0.92, 0.015 * math.exp(-mc["well_kj"] / rt) / (1.0 + 0.015 * math.exp(-mc["well_kj"] / rt)))
            n2_eff = mn["gpu"] * (1.0 - theta_c)
            state_data[str(nw)] = {
                "CO2_barrier_kj": mc["barrier_kj"],
                "CO2_well_kj": mc["well_kj"],
                "N2_barrier_kj": mn["barrier_kj"],
                "CO2_gpu": round(mc["gpu"], 1),
                "N2_gpu": round(n2_eff, 4),
                "selectivity": round(min(mc["gpu"] / max(n2_eff, 1e-12), 99999.0), 1),
                "CO2_profile": prof["CO2"],
                "N2_profile": prof["N2"],
            }

        # Compute ensemble-averaged permeance & selectivity vs Relative Humidity!
        rh_sweep = []
        for rh in rh_grid:
            probs = hydration_probabilities(e_bind, temp_k, rh)
            co2_gpu_mix = sum(probs[nw] * state_data[str(nw)]["CO2_gpu"] for nw in (0, 1, 2))
            n2_gpu_mix = sum(probs[nw] * state_data[str(nw)]["N2_gpu"] for nw in (0, 1, 2))
            sel_mix = co2_gpu_mix / max(n2_gpu_mix, 1e-12)
            rh_sweep.append({
                "RH_pct": int(rh * 100),
                "P_nw": probs,
                "CO2_gpu": round(co2_gpu_mix, 1),
                "N2_gpu": round(n2_gpu_mix, 4),
                "selectivity": round(min(sel_mix, 99999.0), 1),
            })

        results[f"{pld0:.2f}"] = {
            "nominal_pld_A": pld0,
            "h2o_bind_kj": e_bind,
            "z_A": z_grid,
            "by_nw": state_data,
            "rh_sweep": rh_sweep,
        }

        print(f"\n--- Pore PLD0 = {pld0:.2f} A (H2O rim H-bond energy = {e_bind:.1f} kJ/mol) ---")
        for nw in (0, 1, 2):
            sd = state_data[str(nw)]
            print(
                f"  n_H2O = {nw}: dW_CO2 = {sd['CO2_barrier_kj']:>5.2f} kJ/m ({sd['CO2_gpu']:>8.1f} GPU) | "
                f"dW_N2 = {sd['N2_barrier_kj']:>5.2f} kJ/m ({sd['N2_gpu']:>8.4f} GPU) | Sel = {sd['selectivity']}"
            )
        print("  Humidity Ensemble:")
        for r in rh_sweep:
            print(
                f"    RH = {r['RH_pct']:>2d}% | P(0,1,2 H2O)={r['P_nw']} | "
                f"CO2 = {r['CO2_gpu']:>8.1f} GPU | CO2/N2 Sel = {r['selectivity']}"
            )

    out_path = Path(__file__).parent / "humidity_results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
