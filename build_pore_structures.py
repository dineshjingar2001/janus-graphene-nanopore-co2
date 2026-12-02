"""
Generates explicit 3D periodic graphene supercells (.xyz) with Angstrom-scale
oxidized vacancies functionalized as:
  1. Semiquinone-O (C=O) rimmed graphene nanopore (Bondaz et al., Nat. Commun. 2025)
  2. Pyridinic-N (C-N=C) rimmed graphene nanopore (Hsu/Agrawal, Nature Energy 2024)
Plus exports the complete OPLS-AA + TraPPE (CO2, N2) + SPC/E (H2O) ternary force-field parameter table.
"""

import json
import math
from pathlib import Path

CC_BOND = 1.42  # A, sp2 graphene C-C bond length


def generate_graphene_supercell(nx: int = 8, ny: int = 8):
    """Generates orthorhombic 2D graphene sheet centered at (0, 0, 0)."""
    ax = math.sqrt(3.0) * CC_BOND       # 2.4595 A
    ay = 3.0 * CC_BOND                  # 4.2600 A
    lx = nx * ax
    ly = ny * ay

    basis = [
        (0.0, 0.0),
        (0.5 * ax, 0.5 * CC_BOND),
        (0.5 * ax, 1.5 * CC_BOND),
        (0.0, 2.0 * CC_BOND),
    ]
    coords = []
    for ix in range(nx):
        for iy in range(ny):
            for bx, by in basis:
                x = ix * ax + bx - 0.5 * lx
                y = iy * ay + by - 0.5 * ly
                coords.append([round(x, 4), round(y, 4), 0.0])

    # Shift center onto a hexagon center so etching produces a symmetric 6-fold rim
    cx_shift = 0.5 * ax
    cy_shift = 1.0 * CC_BOND
    for c in coords:
        c[0] = round(c[0] - cx_shift, 4)
        c[1] = round(c[1] - cy_shift, 4)
    return coords, round(lx, 4), round(ly, 4)


def build_functionalized_pore_xyz(chemistry: str, etch_radius: float = 2.45):
    """
    Removes central carbon cluster within etch_radius (A) (~12-atom vacancy)
    and functionalizes 2-coordinated dangling rim carbons as either:
      - 'semiquinone_O': C=O carbonyls pointing radially inward (C=O = 1.23 A)
      - 'pyridinic_N': substitutes 2-coordinated rim C with sp2 pyridinic N inside the ring!
    """
    raw_c, lx, ly = generate_graphene_supercell(8, 8)
    kept_c = [c for c in raw_c if math.hypot(c[0], c[1]) > etch_radius]
    n_etched = len(raw_c) - len(kept_c)

    # Identify under-coordinated (<3 neighbors within 1.60 A using 2D periodic minimum image!)
    atoms_out = []
    rim_indices = []
    for i, ci in enumerate(kept_c):
        nbrs = []
        for j, cj in enumerate(kept_c):
            if i == j:
                continue
            dx = ci[0] - cj[0] - round((ci[0] - cj[0]) / lx) * lx
            dy = ci[1] - cj[1] - round((ci[1] - cj[1]) / ly) * ly
            if math.hypot(dx, dy) < 1.62:
                nbrs.append(j)
        if len(nbrs) < 3:
            rim_indices.append((i, nbrs))

    extra_atoms = []
    for i, ci in enumerate(kept_c):
        rim_match = [nbrs for idx, nbrs in rim_indices if idx == i]
        if not rim_match:
            atoms_out.append(("C", ci[0], ci[1], 0.0, 0.00, "CA_bulk"))
        else:
            # Direction pointing inward toward pore center (0, 0)
            r_norm = math.hypot(ci[0], ci[1]) or 1.0
            ux, uy = -ci[0] / r_norm, -ci[1] / r_norm
            if chemistry == "semiquinone_O":
                atoms_out.append(("C", ci[0], ci[1], 0.0, +0.46, "C_carbonyl"))
                ox = round(ci[0] + 1.23 * ux, 4)
                oy = round(ci[1] + 1.23 * uy, 4)
                extra_atoms.append(("O", ox, oy, 0.0, -0.46, "O_semiquinone"))
            elif chemistry == "pyridinic_N":
                # Pyridinic N sits right at the aromatic ring vertex (lone pair facing center!)
                atoms_out.append(("N", ci[0], ci[1], 0.0, -0.52, "N_pyridinic"))
            else:
                raise ValueError(chemistry)

    all_atoms = atoms_out + extra_atoms
    return all_atoms, n_etched, len(rim_indices), (lx, ly, 40.0)


def write_xyz(path: Path, atoms, comment: str):
    lines = [str(len(atoms)), comment]
    for elem, x, y, z, q, atype in atoms:
        lines.append(f"{elem:<3} {x:>9.4f} {y:>9.4f} {z:>9.4f}   # q={q:+.3f} type={atype}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    base_dir = Path(__file__).parent
    struct_dir = base_dir / "structures"
    struct_dir.mkdir(exist_ok=True)

    for chem in ("semiquinone_O", "pyridinic_N"):
        atoms, n_etch, n_rim, box = build_functionalized_pore_xyz(chem, etch_radius=2.45)
        xyz_path = struct_dir / f"graphene_pore_{chem}.xyz"
        write_xyz(
            xyz_path,
            atoms,
            f"{chem} nanoporous single-layer graphene | box={box[0]}x{box[1]}x{box[2]} A | etched={n_etch} C | rim_sites={n_rim}",
        )
        print(f"Generated {xyz_path.name}: {len(atoms)} atoms ({n_etch} C etched, {n_rim} functionalized rim sites)")

    ff_table = {
        "units": {"sigma": "Angstrom", "epsilon": "kJ/mol", "charge": "e", "k_tilt": "kJ/(mol*rad^2)"},
        "combining_rule": "Lorentz-Berthelot (geometric epsilon, arithmetic sigma)",
        "host_rim_chemistries": {
            "semiquinone_O": {
                "source": "OPLS-AA quinone/carbonyl + Bondaz et al. Nat. Commun. 2025",
                "C_carbonyl": {"sigma": 3.55, "epsilon": 0.293, "charge": +0.46},
                "O_semiquinone": {"sigma": 2.96, "epsilon": 0.879, "charge": -0.46, "bond_A": 1.23},
                "k_tilt_out_of_plane": 20.0,
                "geometry_note": "Exocyclic C=O flap singly anchored to rim; large out-of-plane wagging amplitude",
            },
            "pyridinic_N": {
                "source": "OPLS-AA pyridine heterocycle + Hsu/Agrawal Nat. Energy 2024",
                "C_alpha": {"sigma": 3.55, "epsilon": 0.293, "charge": +0.26},
                "N_pyridinic": {"sigma": 3.25, "epsilon": 0.711, "charge": -0.52, "bond_A": 0.0},
                "k_tilt_out_of_plane": 85.0,
                "geometry_note": "Endocyclic sp2 N locked on two sides in aromatic ring; ~4.25x stiffer out-of-plane than C=O",
            },
        },
        "ternary_gases": {
            "CO2_TraPPE": [
                {"site": "C", "offset_A": 0.00, "sigma": 2.80, "epsilon": 0.224, "charge": +0.70},
                {"site": "O", "offset_A": 1.16, "sigma": 3.05, "epsilon": 0.657, "charge": -0.35},
            ],
            "N2_TraPPE": [
                {"site": "COM", "offset_A": 0.00, "sigma": 0.00, "epsilon": 0.000, "charge": +0.964},
                {"site": "N", "offset_A": 0.55, "sigma": 3.31, "epsilon": 0.299, "charge": -0.482},
            ],
            "H2O_SPCE": [
                {"site": "O", "bond_A": 0.00, "sigma": 3.166, "epsilon": 0.650, "charge": -0.8476},
                {"site": "H", "bond_A": 1.00, "angle_deg": 109.47, "sigma": 0.00, "epsilon": 0.000, "charge": +0.4238},
            ],
        },
    }
    (base_dir / "ternary_force_field.json").write_text(json.dumps(ff_table, indent=2), encoding="utf-8")
    print("Exported ternary_force_field.json")


if __name__ == "__main__":
    main()
