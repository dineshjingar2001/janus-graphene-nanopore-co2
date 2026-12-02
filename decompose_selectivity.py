"""
Decomposes WHY CO2 passes while N2 is blocked despite similar kinetic diameters
(3.30 A vs 3.64 A) across dynamic semiquinone (C=O) graphene nanopores:
  1. Pure Steric / Lennard-Jones (charges turned OFF, rigid pore)
  2. Steric + Quadrupole Electrostatics (charges ON, rigid pore)
  3. Full Dynamic C=O Gating + Quadrupole Electrostatics (charges ON, flexible C=O rim)
"""

import json
import random
from pathlib import Path
import simulate_gated_pore as sim


def compute_pmf_custom(nominal_pld: float, temp_k: float, dynamic: bool, use_charges: bool, rng: random.Random):
    orig_coulomb = sim.COULOMB_KJ_A
    if not use_charges:
        sim.COULOMB_KJ_A = 0.0
    try:
        z_grid, prof = sim.compute_pmf(nominal_pld, temp_k, dynamic=dynamic, rng=rng)
    finally:
        sim.COULOMB_KJ_A = orig_coulomb
    return z_grid, prof


def main():
    rng = random.Random(20251202)
    temp_k = 300.0
    pld0 = 2.80  # Representative sub-3A gated pore (smaller than both 3.30 A CO2 and 3.64 A N2!)

    z_grid, steric_only = compute_pmf_custom(pld0, temp_k, dynamic=False, use_charges=False, rng=rng)
    _, rigid_charged = compute_pmf_custom(pld0, temp_k, dynamic=False, use_charges=True, rng=rng)
    _, dyn_charged = compute_pmf_custom(pld0, temp_k, dynamic=True, use_charges=True, rng=rng)

    def summarize(prof_dict):
        res = {}
        for g in ("CO2", "N2"):
            m = sim.tst_metrics(prof_dict[g], g, temp_k)
            res[g] = {
                "barrier_kj": m["barrier_kj"],
                "well_kj": m["well_kj"],
                "gpu": round(m["gpu"], 2),
                "profile": prof_dict[g],
            }
        sel = res["CO2"]["gpu"] / max(res["N2"]["gpu"], 1e-12)
        res["selectivity"] = round(min(sel, 99999.0), 1)
        return res

    out = {
        "nominal_pld_A": pld0,
        "temperature_K": temp_k,
        "z_A": z_grid,
        "stages": {
            "steric_only": summarize(steric_only),
            "rigid_electrostatic": summarize(rigid_charged),
            "dynamic_gated": summarize(dyn_charged),
        },
    }

    out_path = Path(__file__).parent / "decomposition_results.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")

    print(f"=== Energy Decomposition at PLD0 = {pld0:.2f} A, T = 300 K ===")
    for key, label in [
        ("steric_only", "1. Steric Only (Rigid, No Charges)"),
        ("rigid_electrostatic", "2. + Quadrupole Electrostatics (Rigid)"),
        ("dynamic_gated", "3. + Dynamic C=O Gating (Full Model)"),
    ]:
        st = out["stages"][key]
        print(
            f"{label:<40} | "
            f"CO2: dW={st['CO2']['barrier_kj']:>6.2f} kJ/m (well {st['CO2']['well_kj']:>6.2f}), {st['CO2']['gpu']:>8.2f} GPU | "
            f"N2: dW={st['N2']['barrier_kj']:>6.2f} kJ/m (well {st['N2']['well_kj']:>6.2f}), {st['N2']['gpu']:>8.4f} GPU"
        )


if __name__ == "__main__":
    main()
