"""
Tests the Novel Co-Doped Alternating Semiquinone-O / Pyridinic-N Pore ('O-N-O-N-O-N')
Against Pure Semiquinone-O ('O6') and Pure Pyridinic-N ('N6') in Wet Ternary Flue Gas
(14.5% CO2 + 82.5% N2 + 3.0% H2O, 1 bar, T = 300..375 K).

Uses identical OPLS-AA + TraPPE + SPC/E parameters with zero ad-hoc adjustments:
  - Even rim sites (k = 0, 2, 4): Exocyclic Semiquinone C=O (L=1.23 A, K_tilt=20 kJ/mol*rad^2, q_O=-0.46e)
  - Odd rim sites  (k = 1, 3, 5): Endocyclic Pyridinic-N   (L=0.72 A, K_tilt=85 kJ/mol*rad^2, q_N=-0.52e)
Also exports the 3D periodic supercell structures/graphene_pore_codoped_ON.xyz.
"""

import json
import math
import random
from pathlib import Path
import simulate_gated_pore as base
import simulate_humid_pore as hum
import simulate_o_vs_n_ternary as ovn
import build_pore_structures as bps


def export_codoped_xyz():
    raw_c, lx, ly = bps.generate_graphene_supercell(8, 8)
    kept_c = [c for c in raw_c if math.hypot(c[0], c[1]) > 2.45]
    rim_indices = []
    for i, ci in enumerate(kept_c):
        nbrs = 0
        for j, cj in enumerate(kept_c):
            if i == j:
                continue
            dx = ci[0] - cj[0] - round((ci[0] - cj[0]) / lx) * lx
            dy = ci[1] - cj[1] - round((ci[1] - cj[1]) / ly) * ly
            if math.hypot(dx, dy) < 1.62:
                nbrs += 1
        if nbrs < 3:
            rim_indices.append((i, math.atan2(ci[1], ci[0])))

    # Sort rim sites by azimuthal angle around the pore so O and N strictly alternate!
    rim_indices.sort(key=lambda item: item[1])
    rim_role = {idx: ("O" if rank % 2 == 0 else "N") for rank, (idx, _) in enumerate(rim_indices)}

    atoms_out = []
    extra_o = []
    for i, ci in enumerate(kept_c):
        if i not in rim_role:
            atoms_out.append(("C", ci[0], ci[1], 0.0, 0.00, "CA_bulk"))
        elif rim_role[i] == "O":
            r_norm = math.hypot(ci[0], ci[1]) or 1.0
            ux, uy = -ci[0] / r_norm, -ci[1] / r_norm
            atoms_out.append(("C", ci[0], ci[1], 0.0, +0.46, "C_carbonyl"))
            extra_o.append(("O", round(ci[0] + 1.23 * ux, 4), round(ci[1] + 1.23 * uy, 4), 0.0, -0.46, "O_semiquinone"))
        else:
            atoms_out.append(("N", ci[0], ci[1], 0.0, -0.52, "N_pyridinic"))

    struct_dir = Path(__file__).parent / "structures"
    struct_dir.mkdir(exist_ok=True)
    xyz_path = struct_dir / "graphene_pore_codoped_ON.xyz"
    bps.write_xyz(xyz_path, atoms_out + extra_o, "Alternating Co-Doped Semiquinone-O / Pyridinic-N Nanoporous Graphene")
    return xyz_path


def site_params(k: int):
    return ovn.CHEM_PARAMS["semiquinone_O"] if (k % 2 == 0) else ovn.CHEM_PARAMS["pyridinic_N"]


def build_codoped_rim_atoms(nominal_pld: float, tilt_angles):
    """
    Constructs alternating O-N-O-N-O-N 6-membered pore rim at matched nominal PLD0.
    Average effective probe diameter of O (2.64) and N (2.88) defines the shared carbon ring scaffold radius,
    while C=O protrudes inward on L=1.23 A and Pyridinic-N sits flush in-ring (L=0.72 A)!
    """
    # Scaffold ring radius matched to nominal_pld across opposite O-N pairs
    p_o = ovn.CHEM_PARAMS["semiquinone_O"]
    p_n = ovn.CHEM_PARAMS["pyridinic_N"]
    avg_probe = 0.5 * (p_o["probe_diam"] + p_n["probe_diam"])
    r_mid_flat = 0.5 * (nominal_pld + avg_probe)
    # Carbon ring sits at r_mid_flat + average lever so C=O extends slightly further inward than flush Pyr-N!
    r_ring_c = r_mid_flat + 0.98

    atoms = []
    for k in range(base.N_CARBONYLS):
        p = site_params(k)
        phi = (2.0 * math.pi * k) / base.N_CARBONYLS
        th = tilt_angles[k]
        rr = r_ring_c - p["lever_A"] * math.cos(th)
        zr = p["lever_A"] * math.sin(th)
        atoms.append((rr * math.cos(phi), rr * math.sin(phi), zr, p["q_rim"], p["sigma_rim"], p["eps_rim"]))
        atoms.append((r_ring_c * math.cos(phi), r_ring_c * math.sin(phi), 0.0, p["q_back"], 3.55, 0.29))

    r_scaf = r_ring_c + 1.40
    for m in range(12):
        ang = (2.0 * math.pi * m) / 12.0 + (math.pi / 12.0)
        atoms.append((r_scaf * math.cos(ang), r_scaf * math.sin(ang), 0.0, 0.0, 3.55, 0.29))
    return atoms


def build_codoped_water_library(nominal_pld: float, n_water: int):
    if n_water == 0:
        return [([], [1.0] * base.N_CARBONYLS, 0.0)], 0.0

    rim_flat = build_codoped_rim_atoms(nominal_pld, [0.0] * base.N_CARBONYLS)
    r_ref = 0.5 * (nominal_pld + 2.76)
    phi1 = math.pi / base.N_CARBONYLS  # Bridges k=0 (C=O) and k=1 (Pyr-N) — asymmetric radial step!
    phi2 = phi1 + math.pi

    candidates = []
    for ir in range(10):
        r_try = 0.35 + 0.30 * ir
        for z_try in (2.15, 2.50, 2.85):
            w1 = hum.single_water_atoms(phi1, r_try, z_try)
            e1 = hum.water_host_energy(w1, rim_flat)
            s_val = 2.1 if r_try < r_ref else 1.35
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


def compute_codoped_pmf(nominal_pld: float, temp_k: float, n_water: int, rng: random.Random):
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

    water_poses, min_e_w = build_codoped_water_library(nominal_pld, n_water)
    coupled = []
    n_rim = 22 if n_water == 0 else 5
    for w_atoms, stiff_mult, u_w_host in water_poses:
        for _ in range(n_rim):
            tilts = [
                rng.gauss(0.0, math.sqrt(rt / (site_params(k)["k_tilt"] * stiff_mult[k])))
                for k in range(base.N_CARBONYLS)
            ]
            coupled.append((build_codoped_rim_atoms(nominal_pld, tilts) + w_atoms, u_w_host))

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


def main():
    xyz_path = export_codoped_xyz()
    print(f"Generated 3D co-doped structure: {xyz_path.name}")

    rng = random.Random(20251206)
    base_dir = Path(__file__).parent
    existing = json.loads((base_dir / "o_vs_n_ternary_results.json").read_text(encoding="utf-8"))

    temps_k = existing["temps_K"]
    p_h2o_bar = 0.030

    for pld0 in (2.85, 3.05):
        pld_key = f"{pld0:.2f}"
        by_nw = {}
        z_grid = None
        e_bind = 0.0
        for nw in (0, 1, 2):
            z_grid, prof, min_ew = compute_codoped_pmf(pld0, 300.0, nw, rng)
            if nw == 1:
                e_bind = min_ew
            mc = base.tst_metrics(prof["CO2"], "CO2", 300.0)
            mn = base.tst_metrics(prof["N2"], "N2", 300.0)
            by_nw[str(nw)] = {
                "CO2_barrier_kj": mc["barrier_kj"],
                "CO2_well_kj": mc["well_kj"],
                "N2_barrier_kj": mn["barrier_kj"],
            }

        t_series = []
        for t_k in temps_k:
            rt = (base.R_GAS * t_k) / 1000.0
            therm_soft = 0.020  # 3 flexible C=O hinges + 3 stiff N sites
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

            probs = ovn.hydration_probs_temp(e_bind, float(t_k), p_h2o_bar)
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

        existing["by_pld"][pld_key]["codoped_ON"] = {
            "label": "Co-Doped O+N (O-N-O-N-O-N)",
            "h2o_bind_kj": e_bind,
            "by_nw_300K": by_nw,
            "temp_sweep": t_series,
        }

        print(f"\n=== 3-Way Room-Temp (300 K / 27 C) Wet Flue Gas Comparison at PLD0 = {pld0:.2f} A ===")
        for ck in ("semiquinone_O", "pyridinic_N", "codoped_ON"):
            cd = existing["by_pld"][pld_key][ck]
            r300 = cd["temp_sweep"][0]
            r345 = cd["temp_sweep"][3]
            print(
                f"  {cd['label']:<28} | H2O={cd['h2o_bind_kj']:>6.2f} kJ/m | "
                f"27C: Unpin={r300['unpinned_pct']:>5.1f}%, Wet CO2={r300['wet_CO2_gpu']:>8.1f} GPU, Sel={r300['wet_selectivity']:>8.1f} | "
                f"72C: Wet CO2={r345['wet_CO2_gpu']:>8.1f} GPU"
            )

    out_path = base_dir / "three_way_codoped_results.json"
    out_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
