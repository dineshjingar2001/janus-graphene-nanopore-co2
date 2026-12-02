"""
Simulates Thermal Unpinning & Permeance Recovery in Humid Flue Gas (300 K -> 375 K)
for Dynamic Semiquinone (C=O) Graphene Nanopores.

Uses explicit 1-bar flue-gas molar compositions:
  - Case A (Cooled Wet Flue Gas, 100% sum): 3.0 mol% H2O + 14.5 mol% CO2 + 82.5 mol% N2
            (At 300 K, P_sat(H2O) = 0.0353 bar, so 3.0 mol% H2O = 0.030 bar = 85% RH!)
  - Case B (Raw Uncooled Flue Gas, T >= 315 K above 41.5 C dew point):
            8.0 mol% H2O + 13.8 mol% CO2 + 78.2 mol% N2 (P_H2O = 0.080 bar)

Computes at each temperature T in [300, 315, 330, 345, 360, 375] K:
  - Temperature-dependent dynamic PMF barriers & TST permeances for dry (n_w=0) vs hydrated (n_w=1,2)
  - Van 't Hoff / Grand-Canonical H2O rim occupancy P(n_w | T, P_H2O)
  - Percentage recovery of CO2 permeance relative to dry-gas baseline, plus CO2/N2 selectivity!
"""

import json
import math
import random
from pathlib import Path
import simulate_gated_pore as base
import simulate_humid_pore as hum


def hydration_probs_at_p_bar(e_bind_kj: float, temp_k: float, p_h2o_bar: float):
    """
    Grand-canonical pore-mouth hydration probabilities P(n_w = 0, 1, 2) at temperature T
    and water partial pressure p_h2o_bar (bar).
    Uses Delta_G_ads(T) = E_bind - T * Delta_S_eff - RT * ln(p_h2o_bar / 1 bar),
    where -Delta_S_eff = 0.175 kJ/(mol K) (giving +52.5 kJ/mol at 300 K, matching simulate_humid_pore.py).
    """
    if p_h2o_bar <= 1e-8:
        return [1.0, 0.0, 0.0]
    rt = (base.R_GAS * temp_k) / 1000.0
    ds_eff_kj_k = -0.175  # kJ / (mol K)
    dg_site = e_bind_kj - temp_k * ds_eff_kj_k - rt * math.log(p_h2o_bar)

    q0 = 1.0
    q1 = 3.0 * math.exp(-dg_site / rt)
    q2 = 1.5 * math.exp(-(2.0 * dg_site + 4.0) / rt)
    z = q0 + q1 + q2
    return [round(q0 / z, 4), round(q1 / z, 4), round(q2 / z, 4)]


def main():
    rng = random.Random(20251204)
    temps_k = [300, 315, 330, 345, 360, 375]
    plds = [2.80, 3.15, 3.40]

    # Precompute intrinsic state barriers & wells at reference T=300K from humidity_results.json
    # and evaluate exact T-dependent Boltzmann rim/TST rates + van 't Hoff water unpinning!
    humid_ref_path = Path(__file__).parent / "humidity_results.json"
    humid_ref = json.loads(humid_ref_path.read_text(encoding="utf-8"))

    out = {
        "compositions": {
            "3pct_H2O": {"H2O_mol_pct": 3.0, "CO2_mol_pct": 14.5, "N2_mol_pct": 82.5, "P_H2O_bar": 0.030},
            "8pct_H2O": {"H2O_mol_pct": 8.0, "CO2_mol_pct": 13.8, "N2_mol_pct": 78.2, "P_H2O_bar": 0.080},
        },
        "temps_K": temps_k,
        "temps_C": [round(t - 273.15, 1) for t in temps_k],
        "pores": {},
    }

    print("=== Thermal Unpinning Sweep (3.0 mol% H2O + 14.5% CO2 + 82.5% N2 at 1 bar) ===")
    for pld0 in plds:
        key = f"{pld0:.2f}"
        e_bind = humid_ref[key]["h2o_bind_kj"]
        by_nw_ref = humid_ref[key]["by_nw"]

        series_3pct = []
        series_8pct = []

        for t_k in temps_k:
            rt = (base.R_GAS * t_k) / 1000.0
            # Re-evaluate TST permeances at temperature t_k for each hydration state nw = 0, 1, 2
            # Including mild additional thermal C=O softening of barriers with increasing T
            nw_rates = {}
            for nw_str in ("0", "1", "2"):
                ref_st = by_nw_ref[nw_str]
                # Thermal widening slightly reduces steric barrier (~0.025 kJ/mol per K above 300 K)
                w_co2 = max(0.0, ref_st["CO2_barrier_kj"] - 0.025 * (t_k - 300.0))
                w_n2 = max(0.0, ref_st["N2_barrier_kj"] - 0.020 * (t_k - 300.0))
                well_co2 = ref_st["CO2_well_kj"]

                mc = base.tst_metrics([0.0, well_co2, w_co2], "CO2", float(t_k))
                mn = base.tst_metrics([0.0, -6.5, w_n2], "N2", float(t_k))

                # Competitive CO2 occupancy blocking on N2
                y_co2 = 0.145
                theta_c = min(0.92, (y_co2 * 0.1) * math.exp(-well_co2 / rt) / (1.0 + (y_co2 * 0.1) * math.exp(-well_co2 / rt)))
                nw_rates[nw_str] = {
                    "co2_gpu": mc["gpu"],
                    "n2_gpu": mn["gpu"] * (1.0 - theta_c),
                }

            dry_co2_gpu = nw_rates["0"]["co2_gpu"]
            dry_n2_gpu = nw_rates["0"]["n2_gpu"]

            # 3.0 mol% H2O case (valid across all T >= 300 K)
            p3 = hydration_probs_at_p_bar(e_bind, float(t_k), 0.030)
            co2_3 = sum(p3[i] * nw_rates[str(i)]["co2_gpu"] for i in range(3))
            n2_3 = sum(p3[i] * nw_rates[str(i)]["n2_gpu"] for i in range(3))
            rec_3 = round(100.0 * co2_3 / dry_co2_gpu, 1)
            loss_3 = round(100.0 - rec_3, 1)
            series_3pct.append({
                "T_K": t_k,
                "T_C": round(t_k - 273.15, 1),
                "unpinned_pct": round(p3[0] * 100.0, 1),
                "dry_CO2_gpu": round(dry_co2_gpu, 1),
                "humid_CO2_gpu": round(co2_3, 1),
                "recovery_pct": rec_3,
                "decrease_pct": loss_3,
                "selectivity": round(min(co2_3 / max(n2_3, 1e-12), 99999.0), 1),
            })

            # 8.0 mol% H2O raw flue gas (above dew point for T >= 315 K; at 300 K capped at P_sat = 0.0353 bar)
            p_raw = min(0.080, 0.0353) if t_k == 300 else 0.080
            p8 = hydration_probs_at_p_bar(e_bind, float(t_k), p_raw)
            co2_8 = sum(p8[i] * nw_rates[str(i)]["co2_gpu"] for i in range(3))
            n2_8 = sum(p8[i] * nw_rates[str(i)]["n2_gpu"] for i in range(3))
            rec_8 = round(100.0 * co2_8 / dry_co2_gpu, 1)
            series_8pct.append({
                "T_K": t_k,
                "T_C": round(t_k - 273.15, 1),
                "unpinned_pct": round(p8[0] * 100.0, 1),
                "dry_CO2_gpu": round(dry_co2_gpu, 1),
                "humid_CO2_gpu": round(co2_8, 1),
                "recovery_pct": rec_8,
                "decrease_pct": round(100.0 - rec_8, 1),
                "selectivity": round(min(co2_8 / max(n2_8, 1e-12), 99999.0), 1),
            })

        out["pores"][key] = {
            "nominal_pld_A": pld0,
            "h2o_bind_kj": e_bind,
            "3pct_H2O": series_3pct,
            "8pct_H2O": series_8pct,
        }

        print(f"\n--- Pore PLD0 = {pld0:.2f} A (E_bind = {e_bind:.1f} kJ/mol) ---")
        for pt in series_3pct:
            print(
                f"  T={pt['T_K']}K ({pt['T_C']:>4.1f}C) | Unpinned={pt['unpinned_pct']:>5.1f}% | "
                f"Humid CO2={pt['humid_CO2_gpu']:>8.1f} / Dry {pt['dry_CO2_gpu']:>8.1f} GPU "
                f"({pt['recovery_pct']:>5.1f}% retained, -{pt['decrease_pct']:>4.1f}%) | Sel={pt['selectivity']}"
            )

    out_path = Path(__file__).parent / "thermal_recovery_results.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
