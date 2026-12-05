> [!CAUTION]
> **[WITHDRAWN / RETRACTED BY AUTHOR]**
> *The author withdraws the associated ChemRxiv preprint (`https://doi.org/10.26434/chemrxiv.15013297/v1`). Subsequent density functional theory (DFT) calculations showed that the classical force field used here mispredicts the relative water binding of the rim chemistries, which invalidates the central conclusion. This repository is retained solely for archival transparency.*

# [WITHDRAWN] Breaking the Moisture–Permeance Trade-Off in Nanoporous Graphene via Alternating Oxygen–Nitrogen Janus Rim Gating

[![ChemRxiv Preprint](https://img.shields.io/badge/ChemRxiv-10.26434%2Fchemrxiv.15013297%2Fv1-0284C7)](https://doi.org/10.26434/chemrxiv.15013297/v1)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24761158.svg)](https://doi.org/10.5281/zenodo.24761158)
[![ORCID](https://img.shields.io/badge/ORCID-0000--0003--0820--9100-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0000-0003-0820-9100)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B%20(Zero%20Deps)-3776AB?logo=python&logoColor=white)](#quick-start-reproduce-everything-in-15-seconds)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669.svg)](LICENSE)
[![Manuscript PDF](https://img.shields.io/badge/Preprint-PDF%20Included-DC2626)](manuscript/Janus_Graphene_Manuscript.pdf)

**Author:** **Dinesh Kumar**  
*Department of Chemical Engineering, Indian Institute of Science (IISc), Bengaluru 560012, India*  
**Correspondence:** `kdinesh@iisc.ac.in` · **ORCID:** [0000-0003-0820-9100](https://orcid.org/0000-0003-0820-9100)

> 📄 **Read the Compiled 4-Page Preprint PDF:** [`manuscript/Janus_Graphene_Manuscript.pdf`](manuscript/Janus_Graphene_Manuscript.pdf) (Overleaf LaTeX source in [`manuscript/manuscript.tex`](manuscript/manuscript.tex))

---

## Overview & Key Discovery

Atomically thin, nanoporous single-layer graphene ($0.34\text{ nm}$ thickness) promises transformative energy reductions for post-combustion $\text{CO}_2/\text{N}_2$ capture. Recent work ([Bondaz et al., *Nature Communications* **16**, 6252, 2025](https://doi.org/10.1038/s41467-025-61518-2)) demonstrated that exocyclic semiquinone ($\text{C}=\text{O}$) pore rims dynamically flex out of plane to gate $\text{CO}_2$ selectively in **dry** gas, whereas endocyclic pyridinic-nitrogen ($\text{C–N=C}$) rims ([Hsu et al., *Nature Energy* **9**, 964, 2024](https://doi.org/10.1038/s41560-024-01556-0)) achieve high $\text{CO}_2$ affinity. However, industrial flue gas contains **$3\text{–}15\text{ mol}\%\text{ }\text{H}_2\text{O}$**, whose atomic-scale impact on dynamically gated sub-$3.6\text{ \AA}$ graphene pores has remained unmapped.

Using orientation-resolved Boltzmann free-energy integration, DFT-parameterized Rappé–Goddard charge equilibration (**QEq**), **3D Langevin rim dynamics**, and Transition-State Theory (**TST**) across ternary $\text{CO}_2/\text{N}_2/\text{H}_2\text{O}$ flue gas ($300\text{–}375\text{ K}$), this repository establishes three findings:

1. **Moisture–Flexibility Trade-Off in Pure Rims:** Adjacent exocyclic $\text{C}=\text{O}$ flaps ($L = 1.23\text{ \AA}$) strongly chelate bridging $\text{H}_2\text{O}$ ($-59.3$ to $-62.3\text{ kJ mol}^{-1}$), pinning **$59\text{–}84\%$** of pure `O6` pores shut at $27^\circ\text{C}$, whereas flush endocyclic pyridinic-$\text{N}$ (`N6`) resists moisture ($99.8\%$ unpinned) at the cost of $4\times$ lower $\text{CO}_2$ permeance due to aromatic ring stiffness.
2. **Stack-Temperature Thermal Unpinning ($57\text{–}87^\circ\text{C}$):** Operating pure $\text{C}=\text{O}$ membranes directly at warm flue-gas stack temperatures thermally desorbs gate-pinning $\text{H}_2\text{O}$ via van 't Hoff equilibrium, recovering **$85\text{–}97\%$** of dry $\text{CO}_2$ permeance without upstream dehydration.
3. **Alternating `O–N–O–N–O–N` Janus Gate:** Alternating exocyclic $\text{C}=\text{O}$ and endocyclic pyridinic-$\text{N}$ around a single 6-site pore introduces a $0.51\text{ \AA}$ radial step that breaks dual-carbonyl water clamping (**$88.2\%$ unpinned at $27^\circ\text{C}$**) while concentrating $+9.2\%$ negative QEq charge onto three flexible $\text{C}=\text{O}$ hinges—**simultaneously surpassing both pure chemistries at room temperature**.

### Headline Benchmark ($\text{PLD}_0 = 3.05\text{ \AA}$, $27.0^\circ\text{C}$, $14.5\%\text{ }\text{CO}_2 / 82.5\%\text{ }\text{N}_2 / 3.0\%\text{ }\text{H}_2\text{O}$, $1\text{ bar}$)

| Rim Architecture | $E_{\text{bind}}(\text{H}_2\text{O})$ | Unpinned Pores ($27^\circ\text{C}$) | Rim RMS Tilt ($\theta_{\text{rms}}$) | Wet $\text{CO}_2$ Permeance | Wet $\text{CO}_2/\text{N}_2$ Selectivity |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pure Semiquinone-O (`O6`)** | $-59.32\text{ kJ/mol}$ | $41.1\%$ | $13.7^\circ$ | $24,113\text{ GPU}$ | $159.1$ |
| **Pure Pyridinic-N (`N6`)** | $-42.85\text{ kJ/mol}$ | $99.8\%$ | $8.1^\circ$ | $5,928\text{ GPU}$ | $1,125.0$ |
| **★ Co-Doped Janus (`O–N–O–N–O–N`)** | **$-53.50\text{ kJ/mol}$** | **$88.2\%$** | **$8.8^\circ$** | **$29,487\text{ GPU}$** | **$1,734.6$** |

---

## Figures

<p align="center">
  <img src="figures/fig1_pore_architectures.svg" width="100%" alt="Figure 1: Atomic Rim Architectures" />
</p>
<p align="center">
  <img src="figures/fig2_pmf_decomposition.svg" width="100%" alt="Figure 2: Dry Dynamic Gating and Barrier Decomposition" />
</p>
<p align="center">
  <img src="figures/fig3_humidity_unpinning.svg" width="100%" alt="Figure 3: Humid H-Bond Pinning and Stack-Temperature Unpinning" />
</p>
<p align="center">
  <img src="figures/fig4_codoped_discovery.svg" width="100%" alt="Figure 4: Co-Doped Janus Discovery" />
</p>

---

## Repository Structure

```text
├── manuscript/
│   ├── Janus_Graphene_Manuscript.pdf     # Compiled 4-page vector preprint PDF
│   ├── manuscript.tex                    # Overleaf-ready LaTeX source
│   └── manuscript_print.html             # Print-styled HTML version with inline SVGs
├── figures/
│   ├── fig1_pore_architectures.svg       # Atomic O6, N6, and O-N-O-N-O-N schematics
│   ├── fig2_pmf_decomposition.svg        # Dry PMFs & 3-stage barrier decomposition
│   ├── fig3_humidity_unpinning.svg       # H2O gate-pinning & 27-102 °C thermal recovery
│   └── fig4_codoped_discovery.svg        # 3-chemistry wet flux & selectivity-permeance map
├── structures/
│   ├── graphene_pore_semiquinone_O.xyz   # Periodic 19.68 x 34.08 Å O6 supercell (258 atoms)
│   ├── graphene_pore_pyridinic_N.xyz     # Periodic 19.68 x 34.08 Å N6 supercell (250 atoms)
│   └── graphene_pore_codoped_ON.xyz      # Periodic 19.68 x 34.08 Å Janus O-N supercell (253 atoms)
├── hpc_inputs/
│   ├── pw_relax_dft_d3.in                # Quantum ESPRESSO PBE-D3 plane-wave relaxation deck
│   └── in.ternary_umbrella.lammps        # 49-window all-atom LAMMPS Umbrella-Sampling deck
├── simulate_gated_pore.py                # Dry rigid vs. dynamic C=O PMF & TST solver
├── decompose_selectivity.py              # Steric / quadrupole / flexing decomposition
├── simulate_humid_pore.py                # Coupled SPC/E H2O H-bonding & radial water recoil
├── simulate_thermal_recovery.py          # Van 't Hoff thermal unpinning (300-375 K)
├── build_pore_structures.py              # Supercell coordinate builder & force-field exporter
├── simulate_o_vs_n_ternary.py            # Pure O6 vs. N6 ternary flue-gas solver
├── simulate_codoped_on_pore.py           # 3-way O6 vs. N6 vs. Janus O-N solver
├── run_qeq_and_md_codoped.py             # Rappe-Goddard QEq + 3D Langevin MD + Bennett-Chandler kappa
├── generate_publication_figures.py       # Vector SVG figure generator
├── compile_pdf_native.py                 # Pure-Python PDF 1.4 vector manuscript compiler
├── run_all.py                            # One-command full reproducibility pipeline
├── CITATION.cff                          # GitHub citation metadata
└── LICENSE                               # MIT License
```

---

## Quick Start (Reproduce Everything in `<15` Seconds)

Every simulation, QEq solver, Langevin integrator, SVG figure builder, and native PDF compiler is implemented using **pure Python 3.10+ standard library** (`math`, `random`, `json`) for guaranteed zero-dependency reproducibility on any laptop or cluster:

```bash
python run_all.py
```

For cluster-scale *ab initio* DFT relaxation and multi-nanosecond explicit-water Umbrella Sampling, see [`hpc_inputs/pw_relax_dft_d3.in`](hpc_inputs/pw_relax_dft_d3.in) (Quantum ESPRESSO) and [`hpc_inputs/in.ternary_umbrella.lammps`](hpc_inputs/in.ternary_umbrella.lammps) (LAMMPS `colvars`).

---

## Citation

```bibtex
@article{kumar2026janus,
  author       = {Kumar, Dinesh},
  title        = {Breaking the Moisture--Permeance Trade-Off in Nanoporous Graphene via Alternating Oxygen--Nitrogen Janus Rim Gating},
  journal      = {ChemRxiv},
  year         = {2026},
  doi          = {10.26434/chemrxiv.15013297/v1},
  url          = {https://doi.org/10.26434/chemrxiv.15013297/v1},
  note         = {Code \& Data Archive DOI: 10.5281/zenodo.24761158; ORCID: 0000-0003-0820-9100}
}
```

### Scope & AI Disclosure
All free-energy profiles, QEq partial charges, and 3D Langevin TST rates in this repository derive from deterministic/stochastic molecular mechanics and statistical thermodynamics scripts (`gated_graphene_pore_sim`), paired with Quantum ESPRESSO and LAMMPS input decks for HPC trajectory validation. Simulation scripting and manuscript preparation were assisted by Google Antigravity AI and verified by the author.
