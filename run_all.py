"""
Master end-to-end reproducibility runner for the Janus Co-Doped Graphene Nanopore study.
Requires ONLY the Python 3.10+ standard library (zero external packages required).

Re-computes all atomic structures, PMF profiles, QEq charges, 3D Langevin MD rim dynamics,
vector SVG figures, HTML manuscript, and native 4-page vector PDF in <15 seconds.
"""

import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent

PIPELINE = [
    ("1/9  Dry Dynamic C=O Gating PMFs (PLD0 = 2.65-3.40 Å)", "simulate_gated_pore.py"),
    ("2/9  3-Stage Steric / Quadrupole / Flexing Decomposition", "decompose_selectivity.py"),
    ("3/9  Humid H2O Gate-Pinning & Radial Water Recoil", "simulate_humid_pore.py"),
    ("4/9  Van 't Hoff Stack-Temperature Unpinning (300-375 K)", "simulate_thermal_recovery.py"),
    ("5/9  Periodic 3D Graphene Pore Supercells (.xyz + Force Field)", "build_pore_structures.py"),
    ("6/9  Pure Semiquinone-O vs. Pyridinic-N Ternary Comparison", "simulate_o_vs_n_ternary.py"),
    ("7/9  3-Way Discovery: Alternating O-N-O-N-O-N Janus Gate", "simulate_codoped_on_pore.py"),
    ("8/9  Rappe-Goddard QEq + 3D Langevin MD & Figures", "run_qeq_and_md_codoped.py"),
    ("9/9  Vector Figures & 4-Page PDF Manuscript Compilation", "generate_publication_figures.py"),
]


def main():
    t0 = time.time()
    print("=" * 74)
    print("  Janus Graphene Nanopore CO2/N2/H2O Reproducibility Suite")
    print("  Author: Dinesh Kumar (Dept. of Chemical Engineering, IISc Bengaluru)")
    print("=" * 74)
    for label, script in PIPELINE:
        print(f"\n>>> Running [{label}] -> {script}")
        res = subprocess.run([sys.executable, str(BASE_DIR / script)], cwd=str(BASE_DIR))
        if res.returncode != 0:
            sys.exit(res.returncode)

    # Also compile HTML + native PDF if compile_pdf_native.py is present
    for extra in ("build_manuscript_html.py", "compile_pdf_native.py"):
        p = BASE_DIR / extra
        if p.exists():
            print(f"\n>>> Compiling -> {extra}")
            subprocess.run([sys.executable, str(p)], cwd=str(BASE_DIR), check=True)

    dt = time.time() - t0
    print("\n" + "=" * 74)
    print(f"  ALL SIMULATIONS, FIGURES & MANUSCRIPT COMPILED SUCCESSFULLY in {dt:.2f}s")
    print("=" * 74)


if __name__ == "__main__":
    main()
