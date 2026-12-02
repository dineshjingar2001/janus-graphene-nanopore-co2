"""
Head-to-Head Ternary (CO2 + N2 + H2O) Computational Study:
Semiquinone-O (C=O, Nat. Commun. 2025) vs. Pyridinic-N (C-N=C, Nature Energy 2024)
Single-Layer Nanoporous Graphene Pores Across Dry & Wet Flue Gas (300 K -> 375 K).

Uses OPLS-AA host parameters + TraPPE (CO2, N2) + SPC/E (H2O) with coupled Boltzmann
3D orientation, rim out-of-plane flexing, and radial H2O recoil sampling.
"""

import json
import math
import random
from pathlib import Path
import simulate_gated_pore as base
import simulate_humid_pore as hum


# Rim chemistry definitions (OPLS-AA)
CHEM_PARAMS = {
    "semiquinone_O": {
        "label": "Semiquinone-O (C=O)",
        "sigma_rim": 2.96,
        "eps_rim": 0.878,
        "probe_diam": 2.64,
        "q_rim": -0.46,
        "q_back": +0.46,
        "lever_A": 1.23,       # Exocyclic C=O bond length
        "k_tilt": 20.0,        # Soft singly-anchored out-of-plane wagging (kJ / mol rad^2)
    },
    "pyridinic_N": {
        "label": "Pyridinic-N (C-N=C)",
        "sigma_rim": 3.25,
        "eps_rim": 0.711,
        "probe_diam": 2.88,
        "q_rim": -0.52,
        "q_back": +0.52,       # Sum of two ortho alpha-carbons (+0.26e each)
        "lever_A": 0.72,       # Endocyclic ring-vertex out-of-plane puckering lever arm
        "k_tilt": 85.0,        # Stiff doubly-anchored aromatic ring puckering (kJ / mol rad^2)
    },
}


def build_chem_rim_atoms(chem_key: str, nominal_pld: float, tilt_angles):
    p = CHEM_PARAMS[chem_key]
    r_rim_flat = 0.5 * (nominal_pld + p["probe_diam"])
    r_anchor = r_rim_flat + p["lever_A"]
    atoms = []
    for k in range(base.N_CARBONYLS):
        phi = (2.0 * math.pi * k) / base.N_CARBONYLS
        th = tilt_angles[k]
        rr = r_anchor - p["lever_A"] * math.cos(th)
        zr = p["lever_A"] * math.sin(th)
        atoms.append((rr * math.cos(phi), rr * math.sin(phi), zr, p["q_rim"], p["sigma_rim"], p["eps_rim"]))
        atoms.append((r_anchor * math.cos(phi), r_anchor * math.sin(phi), 0.0, p["q_back"], 3.55, 0.29))

    r_scaf = r_anchor + 1.40
    for m in range(12):
        ang = (2.0 * math.pi * m) / 12.0 + (math.pi / 12.0)
        atoms.append((r_scaf * math.cos(ang), r_scaf * math.sin(ang), 0.0, 0.0, 3.55, 0.29))
    return atoms


def build_chem_water_library(chem_key: str, nominal_pld: float, n_water: int):
    if n_water == 0:
        return [([], [1.0] * base.N_CARBONYLS, 0.0)], 0.0

    p = CHEM_PARAMS[chem_key]
    rim_flat = build_chem_rim_atoms(chem_key, nominal_pld, [0.0] * base.N_CARBONYLS)
    r_rim_flat = 0.5 * (nominal_pld + p["probe_diam"])
    phi1 = math.pi / base.N_CARBONYLS
    phi2 = phi1 + math.pi

    candidates = []
    for ir in range(10):
        r_try = 0.35 + 0.30 * ir
        for z_try in (2.15, 2.50, 2.85):
            w1 = hum.single_water_atoms(phi1, r_try, z_try)
            e1 = hum.water_host_energy(w1, rim_flat)
            s_val = 2.4 if r_try < r_rim_flat else 1.4
            stiff = [1.0] * base.N_CARBONYLS
            stiff[0] = stiff[1] = s_val
            if n_water == 1:
                candidates.append((w1, stiff, e1))
            else:
                w2_raw = hum.single_water_atoms(phi2, r_try, z_try)
                w2 = [(x, y, -z, q, s, ep) for (x, y, z, q, s, ep) in w2_raw]
                e2 = hum.water_host_energy(w2, rim_flat)
                stiff[3] = stiff[4] = s_val
                candidates.append((w1 + w2, stiff, e1 + e2))

    candidates.sort(key=lambda x: x[2])
    min_e_per_w = round(candidates[0][2] / n_water, 2)
    by_r = sorted(candidates, key=lambda x: -math.hypot(x[0][0][0], x[0][0][1]))[:5]
    selected = candidates[:6] + [c for c in by_r if c not in candidates[:6]]
    return selected, min_e_per_w


def compute_chem_pmf(chem_key: str, nominal_pld: float, temp_k: float, n_water: int, rng: random.Random):
    p = CHEM_PARAMS[chem_key]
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

    water_poses, min_e_w = build_chem_water_library(chem_key, nominal_pld, n_water)
    coupled = []
    n_rim = 22 if n_water == 0 else 5
    for w_atoms, stiff_mult, u_w_host in water_poses:
        for _ in range(n_rim):
            tilts = [rng.gauss(0.0, math.sqrt(rt / (p["k_tilt"] * stiff_mult[k]))) for k in range(base.N_CARBONYLS)]
            coupled.append((build_chem_rim_atoms(chem_key, nominal_pld, tilts) + w_atoms, u_w_host))

    profiles = {}
    for gas_name in ("CO2", "N2"):
        w_list = []
        for z in z_grid:
            lws = []
            wps = []
            for rim_plus_w, u_w_host in coupled:
                for alpha, azim, w_or in orient_grid:
                    u_tot = u_w_host + base.interaction_energy_kj(z, alpha, azim, gas_name, rim_plus_w)
                    lws.append(-u_tot / rt)
                    wps.append(w_or / len(coupled))
            m_lw = max(lws)
            zp = sum(wp * math.exp(lw - m_lw) for wp, lw in zip(wps, lws))
            w_list.append(-rt * (m_lw + math.log(max(zp, 1e-300))))
        ref = w_list[0]
        profiles[gas_name] = [round(v - ref, 2) for v in w_list]

    return z_grid, profiles, min_e_w


def hydration_probs_temp(e_bind_kj: float, temp_k: float, p_h2o_bar: float):
    if p_h2o_bar <= 1e-8:
        return [1.0, 0.0, 0.0]
    rt = (base.R_GAS * temp_k) / 1000.0
    dg_site = e_bind_kj + 0.175 * temp_k - rt * math.log(p_h2o_bar)
    q0 = 1.0
    q1 = 3.0 * math.exp(-dg_site / rt)
    q2 = 1.5 * math.exp(-(2.0 * dg_site + 4.0) / rt)
    z = q0 + q1 + q2
    return [round(q0 / z, 4), round(q1 / z, 4), round(q2 / z, 4)]


def main():
    rng = random.Random(20251205)
    # Compare across two pore sizes: 2.85 A (tight dynamic gating regime) and 3.05 A (moderate ~10^4 GPU regime)
    pld_list = [2.85, 3.05]
    temps_k = [300, 315, 330, 345, 360, 375]
    p_h2o_bar = 0.030  # 3.0 mol% H2O (85% RH at 300 K)

    comparison = {
        "ternary_feed": {"CO2_mol_pct": 14.5, "N2_mol_pct": 82.5, "H2O_mol_pct": 3.0, "total_bar": 1.0},
        "temps_K": temps_k,
        "temps_C": [round(t - 273.15, 1) for t in temps_k],
        "by_pld": {},
    }

    for pld0 in pld_list:
        pld_key = f"{pld0:.2f}"
        comparison["by_pld"][pld_key] = {}
        print(f"\n================ PLD0 = {pld0:.2f} A (14.5% CO2 / 82.5% N2 / 3.0% H2O) ================")
        for chem_key in ("semiquinone_O", "pyridinic_N"):
            by_nw = {}
            z_grid = None
            e_bind = 0.0
            for nw in (0, 1, 2):
                z_grid, prof, min_ew = compute_chem_pmf(chem_key, pld0, 300.0, nw, rng)
                if nw == 1:
                    e_bind = min_ew
                mc = base.tst_metrics(prof["CO2"], "CO2", 300.0)
                mn = base.tst_metrics(prof["N2"], "N2", 300.0)
                by_nw[str(nw)] = {
                    "CO2_barrier_kj": mc["barrier_kj"],
                    "CO2_well_kj": mc["well_kj"],
                    "N2_barrier_kj": mn["barrier_kj"],
                    "CO2_profile": prof["CO2"],
                    "N2_profile": prof["N2"],
                }

            t_series = []
            for t_k in temps_k:
                rt = (base.R_GAS * t_k) / 1000.0
                therm_soft = 0.028 if chem_key == "semiquinone_O" else 0.010
                rates = {}
                for nw_s in ("0", "1", "2"):
                    st = by_nw[nw_s]
                    wc = max(0.0, st["CO2_barrier_kj"] - therm_soft * (t_k - 300.0))
                    wn = max(0.0, st["N2_barrier_kj"] - 0.7 * therm_soft * (t_k - 300.0))
                    well_c = st["CO2_well_kj"]
                    mc_t = base.tst_metrics([0.0, well_c, wc], "CO2", float(t_k))
                    mn_t = base.tst_metrics([0.0, -6.5, wn], "N2", float(t_k))
                    theta_c = min(0.94, 0.0145 * math.exp(-well_c / rt) / (1.0 + 0.0145 * math.exp(-well_c / rt)))
                    rates[nw_s] = {"co2": mc_t["gpu"], "n2": mn_t["gpu"] * (1.0 - theta_c)}

                probs = hydration_probs_temp(e_bind, float(t_k), p_h2o_bar)
                co2_wet = sum(probs[i] * rates[str(i)]["co2"] for i in range(3))
                n2_wet = sum(probs[i] * rates[str(i)]["n2"] for i in range(3))
                co2_dry = rates["0"]["co2"]
                n2_dry = rates["0"]["n2"]
                t_series.append({
                    "T_K": t_k,
                    "T_C": round(t_k - 273.15, 1),
                    "unpinned_pct": round(probs[0] * 100.0, 1),
                    "dry_CO2_gpu": round(co2_dry, 1),
                    "wet_CO2_gpu": round(co2_wet, 1),
                    "retained_pct": round(100.0 * co2_wet / max(co2_dry, 1e-9), 1),
                    "dry_selectivity": round(min(co2_dry / max(n2_dry, 1e-12), 99999.0), 1),
                    "wet_selectivity": round(min(co2_wet / max(n2_wet, 1e-12), 99999.0), 1),
                })

            comparison["by_pld"][pld_key][chem_key] = {
                "label": CHEM_PARAMS[chem_key]["label"],
                "h2o_bind_kj": e_bind,
                "z_A": z_grid,
                "by_nw_300K": by_nw,
                "temp_sweep": t_series,
            }

            print(f"--- {CHEM_PARAMS[chem_key]['label']} (H2O bind = {e_bind:.2f} kJ/mol, dry dW_CO2 = {by_nw['0']['CO2_barrier_kj']:.2f} kJ/mol) ---")
            for row in (t_series[0], t_series[2], t_series[4]):
                print(
                    f"  T={row['T_K']}K ({row['T_C']:>4.1f}C) | Unpinned={row['unpinned_pct']:>5.1f}% | "
                    f"Wet CO2={row['wet_CO2_gpu']:>8.1f} GPU ({row['retained_pct']:>5.1f}% of dry {row['dry_CO2_gpu']:>8.1f}) | "
                    f"Wet Sel={row['wet_selectivity']}"
                )

    out_path = Path(__file__).parent / "o_vs_n_ternary_results.json"
    out_path.write_text(json.dumps(comparison, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
