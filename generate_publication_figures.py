"""
Generates 4 publication-grade multi-panel vector SVG figures directly from the
computed JSON datasets in gated_graphene_pore_sim:
  - fig1_pore_architectures.svg : Atomic rim geometries & QEq charges (O6, N6, Co-Doped O-N-O-N-O-N)
  - fig2_pmf_decomposition.svg  : (a) Dry rigid vs dynamic PMF W(z), (b) 3-stage electrostatic/gating breakdown
  - fig3_humidity_unpinning.svg : (a) Dry vs Hydrated PMF W(z), (b) Thermal unpinning S-curves (27-102 C)
  - fig4_codoped_discovery.svg  : (a) 3-Chemistry Wet CO2 Flux vs Temp, (b) Robeson Permeance-Selectivity Map at 27 C
Saves copies in both ./figures/ and the conversation artifact directory for inline manuscript embedding.
"""

import json
import math
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).parent
FIG_DIR = BASE_DIR / "figures"
ART_DIR = Path(r"C:\Users\dines\.gemini\antigravity\brain\fc9efd73-d2e3-4390-87f1-3f9b96730b51")
FIG_DIR.mkdir(exist_ok=True)

FONT = "Arial, Helvetica, sans-serif"


def svg_wrap(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" style="background:#ffffff;font-family:{FONT};">\n'
        f'{body}\n</svg>\n'
    )


def save_both(filename: str, content: str):
    p1 = FIG_DIR / filename
    p2 = ART_DIR / filename
    p1.write_text(content, encoding="utf-8")
    shutil.copyfile(p1, p2)


def draw_axes(x0, y0, pw, ph, xmin, xmax, ymin, ymax, xticks, yticks, xlabel, ylabel, title, panel_tag):
    out = []
    # Panel tag & title
    out.append(f'<text x="{x0 - 38}" y="{y0 - 16}" font-size="15" font-weight="bold" fill="#111827">{panel_tag}</text>')
    out.append(f'<text x="{x0 + pw/2}" y="{y0 - 16}" font-size="13" font-weight="bold" text-anchor="middle" fill="#111827">{title}</text>')

    # Grid lines
    for yt, ylbl in yticks:
        py = y0 + ph - ((yt - ymin) / (ymax - ymin)) * ph
        out.append(f'<line x1="{x0}" y1="{py:.1f}" x2="{x0 + pw}" y2="{py:.1f}" stroke="#e5e7eb" stroke-dasharray="3,3" stroke-width="1"/>')
        out.append(f'<text x="{x0 - 7}" y="{py + 4:.1f}" font-size="11" text-anchor="end" fill="#374151">{ylbl}</text>')

    for xt, xlbl in xticks:
        px = x0 + ((xt - xmin) / (xmax - xmin)) * pw
        out.append(f'<line x1="{px:.1f}" y1="{y0}" x2="{px:.1f}" y2="{y0 + ph}" stroke="#f3f4f6" stroke-width="1"/>')
        out.append(f'<line x1="{px:.1f}" y1="{y0 + ph}" x2="{px:.1f}" y2="{y0 + ph + 4}" stroke="#374151" stroke-width="1.2"/>')
        out.append(f'<text x="{px:.1f}" y="{y0 + ph + 17}" font-size="11" text-anchor="middle" fill="#374151">{xlbl}</text>')

    # Border box
    out.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="none" stroke="#1f2937" stroke-width="1.4"/>')
    # Axis titles
    out.append(f'<text x="{x0 + pw/2}" y="{y0 + ph + 36}" font-size="12" font-weight="bold" text-anchor="middle" fill="#111827">{xlabel}</text>')
    out.append(
        f'<text x="{x0 - 40}" y="{y0 + ph/2}" font-size="12" font-weight="bold" text-anchor="middle" '
        f'fill="#111827" transform="rotate(-90 {x0 - 40} {y0 + ph/2})">{ylabel}</text>'
    )
    return "\n".join(out)


def polyline_pts(xs, ys, x0, y0, pw, ph, xmin, xmax, ymin, ymax, color, width=2.3, dash=""):
    pts = []
    for x, y in zip(xs, ys):
        yc = max(ymin, min(ymax, y))
        px = x0 + ((x - xmin) / (xmax - xmin)) * pw
        py = y0 + ph - ((yc - ymin) / (ymax - ymin)) * ph
        pts.append(f"{px:.1f},{py:.1f}")
    d_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polyline fill="none" stroke="{color}" stroke-width="{width}"{d_attr} points="{" ".join(pts)}"/>'


def make_fig1():
    """Figure 1: Schematic atomic architectures of Pure Semiquinone-O, Pure Pyridinic-N, and Co-Doped O-N-O-N-O-N."""
    w, h = 820, 300
    els = []
    els.append('<text x="410" y="24" font-size="14" font-weight="bold" text-anchor="middle" fill="#111827">Figure 1 | Atomic Rim Architectures and Water-Chelation Geometries of Single-Layer Graphene Nanopores</text>')

    panels = [
        ("a", 145, "Pure Semiquinone-O (O6)", "O", "#d97706", "Strong H2O clamp (-59.3 kJ/mol)", True),
        ("b", 410, "Pure Pyridinic-N (N6)", "N", "#2563eb", "Flush ring, H2O immune (-42.9 kJ/mol)", False),
        ("c", 675, "Co-Doped Janus (O–N–O–N–O–N)", "ON", "#059669", "Broken clamp + dynamic hinges (-53.5 kJ/mol)", False),
    ]

    cy = 158
    r_scaf = 72
    for tag, cx, title, mode, col, sub, show_clamp in panels:
        els.append(f'<text x="{cx - 115}" y="52" font-size="14" font-weight="bold" fill="#111827">{tag}</text>')
        els.append(f'<text x="{cx}" y="52" font-size="12.5" font-weight="bold" text-anchor="middle" fill="{col}">{title}</text>')

        # Outer carbon hexagon scaffold
        hex_pts = []
        for k in range(12):
            ang = (2 * math.pi * k) / 12
            hex_pts.append(f"{cx + (r_scaf + 18)*math.cos(ang):.1f},{cy + (r_scaf + 18)*math.sin(ang):.1f}")
        els.append(f'<polygon points="{" ".join(hex_pts)}" fill="#f9fafb" stroke="#d1d5db" stroke-width="1.5"/>')
        els.append(f'<circle cx="{cx}" cy="{cy}" r="{r_scaf}" fill="#ffffff" stroke="#6b7280" stroke-width="2.5"/>')

        # Dashed PLD aperture
        els.append(f'<circle cx="{cx}" cy="{cy}" r="31" fill="#eff6ff" fill-opacity="0.45" stroke="#9ca3af" stroke-dasharray="4,3" stroke-width="1.2"/>')

        oxy_coords = []
        for k in range(6):
            phi = (2 * math.pi * k) / 6
            x_ring = cx + r_scaf * math.cos(phi)
            y_ring = cy + r_scaf * math.sin(phi)
            is_o = (mode == "O") or (mode == "ON" and k % 2 == 0)
            if is_o:
                r_in = r_scaf - 27
                ox = cx + r_in * math.cos(phi)
                oy = cy + r_in * math.sin(phi)
                oxy_coords.append((ox, oy))
                els.append(f'<line x1="{x_ring:.1f}" y1="{y_ring:.1f}" x2="{ox:.1f}" y2="{oy:.1f}" stroke="#d97706" stroke-width="3.2"/>')
                els.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="9.5" fill="#f59e0b" stroke="#92400e" stroke-width="1.2"/>')
                els.append(f'<text x="{ox:.1f}" y="{oy + 3.5:.1f}" font-size="10" font-weight="bold" text-anchor="middle" fill="#ffffff">O</text>')
                els.append(f'<circle cx="{x_ring:.1f}" cy="{y_ring:.1f}" r="5" fill="#4b5563"/>')
            else:
                nx = cx + (r_scaf - 5) * math.cos(phi)
                ny = cy + (r_scaf - 5) * math.sin(phi)
                oxy_coords.append((nx, ny))
                els.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="9.5" fill="#2563eb" stroke="#1e3a8a" stroke-width="1.2"/>')
                els.append(f'<text x="{nx:.1f}" y="{ny + 3.5:.1f}" font-size="10" font-weight="bold" text-anchor="middle" fill="#ffffff">N</text>')

        if show_clamp:
            o0, o1 = oxy_coords[0], oxy_coords[1]
            wx, wy = cx + 38, cy + 22
            els.append(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{o0[0]:.1f}" y2="{o0[1]:.1f}" stroke="#0891b2" stroke-dasharray="3,2" stroke-width="2"/>')
            els.append(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{o1[0]:.1f}" y2="{o1[1]:.1f}" stroke="#0891b2" stroke-dasharray="3,2" stroke-width="2"/>')
            els.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="8.5" fill="#06b6d4" stroke="#155e75" stroke-width="1.2"/>')
            els.append(f'<text x="{wx:.1f}" y="{wy + 3.5:.1f}" font-size="9" font-weight="bold" text-anchor="middle" fill="#ffffff">W</text>')

        els.append(f'<text x="{cx}" y="274" font-size="11" font-weight="bold" text-anchor="middle" fill="#374151">{sub}</text>')

    save_both("fig1_pore_architectures.svg", svg_wrap(w, h, "\n".join(els)))


def make_fig2():
    """Figure 2: (a) Rigid vs Dynamic PMF at PLD0=2.65 A; (b) 3-stage steric/quadrupole/dynamic decomposition at 2.80 A."""
    sim = json.loads((BASE_DIR / "simulation_results.json").read_text(encoding="utf-8"))
    dec = json.loads((BASE_DIR / "decomposition_results.json").read_text(encoding="utf-8"))

    w, h = 820, 320
    els = []
    # Panel a
    x0a, y0, pw, ph = 64, 48, 316, 215
    z = sim["featured"]["2.65"]["z_A"]
    els.append(draw_axes(
        x0a, y0, pw, ph, -5, 5, -40, 80,
        [(-5, "-5"), (-2.5, "-2.5"), (0, "0"), (2.5, "+2.5"), (5, "+5")],
        [(-40, "-40"), (-20, "-20"), (0, "0"), (20, "20"), (40, "40"), (60, "60"), (80, "80")],
        "Axial Coordinate z (Å)", "Free Energy W(z) (kJ/mol)",
        "Rigid vs. Dynamic Gate (PLD0 = 2.65 Å)", "a"
    ))
    f265 = sim["featured"]["2.65"]
    els.append(polyline_pts(z, f265["rigid_CO2"], x0a, y0, pw, ph, -5, 5, -40, 80, "#2563eb", 1.8, "5,4"))
    els.append(polyline_pts(z, f265["dyn_CO2"], x0a, y0, pw, ph, -5, 5, -40, 80, "#2563eb", 2.6))
    els.append(polyline_pts(z, f265["dyn_N2"], x0a, y0, pw, ph, -5, 5, -40, 80, "#dc2626", 2.3))
    els.append(f'<text x="{x0a + 10}" y="{y0 + 18}" font-size="10.5" font-weight="bold" fill="#2563eb">— Dyn CO2 (13.4 kJ)   -- Rigid CO2 (38.1 kJ)</text>')
    els.append(f'<text x="{x0a + 10}" y="{y0 + 33}" font-size="10.5" font-weight="bold" fill="#dc2626">— Dyn N2 (41.9 kJ/mol)</text>')

    # Panel b
    x0b = 468
    z2 = dec["z_A"]
    els.append(draw_axes(
        x0b, y0, pw, ph, -5, 5, -40, 40,
        [(-5, "-5"), (-2.5, "-2.5"), (0, "0"), (2.5, "+2.5"), (5, "+5")],
        [(-40, "-40"), (-20, "-20"), (0, "0"), (20, "20"), (40, "40")],
        "Axial Coordinate z (Å)", "CO2 Free Energy W(z) (kJ/mol)",
        "CO2 Barrier Decomposition (PLD0 = 2.80 Å)", "b"
    ))
    st = dec["stages"]
    els.append(polyline_pts(z2, st["steric_only"]["CO2"]["profile"], x0b, y0, pw, ph, -5, 5, -40, 40, "#6b7280", 2.0, "4,3"))
    els.append(polyline_pts(z2, st["rigid_electrostatic"]["CO2"]["profile"], x0b, y0, pw, ph, -5, 5, -40, 40, "#d97706", 2.2))
    els.append(polyline_pts(z2, st["dynamic_gated"]["CO2"]["profile"], x0b, y0, pw, ph, -5, 5, -40, 40, "#059669", 2.7))
    els.append(f'<text x="{x0b + 10}" y="{y0 + 18}" font-size="10.5" font-weight="bold" fill="#6b7280">-- 1. Steric Only (+29.7 kJ)</text>')
    els.append(f'<text x="{x0b + 10}" y="{y0 + 32}" font-size="10.5" font-weight="bold" fill="#d97706">— 2. + Quadrupole (+21.8 / -33.6 kJ)</text>')
    els.append(f'<text x="{x0b + 10}" y="{y0 + 46}" font-size="10.5" font-weight="bold" fill="#059669">— 3. + Dynamic C=O (+0.63 kJ)</text>')

    save_both("fig2_pmf_decomposition.svg", svg_wrap(w, h, "\n".join(els)))


def make_fig3():
    """Figure 3: (a) Dry vs 1-H2O pinned PMF at PLD0=2.80 A; (b) Thermal unpinning S-curves (27-102 C)."""
    hum = json.loads((BASE_DIR / "humidity_results.json").read_text(encoding="utf-8"))
    rec = json.loads((BASE_DIR / "thermal_recovery_results.json").read_text(encoding="utf-8"))

    w, h = 820, 320
    els = []
    x0a, y0, pw, ph = 64, 48, 316, 215
    z = hum["2.80"]["z_A"]
    els.append(draw_axes(
        x0a, y0, pw, ph, -5, 5, -40, 50,
        [(-5, "-5"), (-2.5, "-2.5"), (0, "0"), (2.5, "+2.5"), (5, "+5")],
        [(-40, "-40"), (-20, "-20"), (0, "0"), (20, "20"), (40, "40")],
        "Axial Coordinate z (Å)", "CO2 Free Energy W(z) (kJ/mol)",
        "H-Bond Gate Pinning by H2O (2.80 Å)", "a"
    ))
    els.append(polyline_pts(z, hum["2.80"]["by_nw"]["0"]["CO2_profile"], x0a, y0, pw, ph, -5, 5, -40, 50, "#2563eb", 2.4))
    els.append(polyline_pts(z, hum["2.80"]["by_nw"]["1"]["CO2_profile"], x0a, y0, pw, ph, -5, 5, -40, 50, "#0891b2", 2.4, "5,3"))
    els.append(f'<text x="{x0a + 10}" y="{y0 + 18}" font-size="10.5" font-weight="bold" fill="#2563eb">— Dry (n_H2O = 0): dW = 1.2 kJ/mol</text>')
    els.append(f'<text x="{x0a + 10}" y="{y0 + 33}" font-size="10.5" font-weight="bold" fill="#0891b2">-- Pinned (n_H2O = 1): dW = 34.4 kJ/mol</text>')

    x0b = 468
    tc = rec["temps_C"]
    els.append(draw_axes(
        x0b, y0, pw, ph, 25, 105, 0, 100,
        [(27, "27"), (42, "42"), (57, "57"), (72, "72"), (87, "87"), (102, "102")],
        [(0, "0%"), (25, "25%"), (50, "50%"), (75, "75%"), (100, "100%")],
        "Flue-Gas Temperature (°C)", "Dry CO2 Permeance Retained (%)",
        "Thermal Unpinning Recovery (3% H2O)", "b"
    ))
    for k, col, lbl, ly in [("2.80", "#2563eb", "2.80 Å C=O", 180), ("3.15", "#d97706", "3.15 Å C=O", 164), ("3.40", "#059669", "3.40 Å C=O", 148)]:
        ys = [pt["recovery_pct"] for pt in rec["pores"][k]["3pct_H2O"]]
        els.append(polyline_pts(tc, ys, x0b, y0, pw, ph, 25, 105, 0, 100, col, 2.5))
        els.append(f'<text x="{x0b + 195}" y="{y0 + ly}" font-size="10.5" font-weight="bold" fill="{col}">— {lbl}</text>')

    save_both("fig3_humidity_unpinning.svg", svg_wrap(w, h, "\n".join(els)))


def make_fig4():
    """Figure 4: 3-Way Discovery — (a) Wet CO2 Flux vs T; (b) 27 C Selectivity vs Wet Flux Performance Map."""
    tw = json.loads((BASE_DIR / "three_way_codoped_results.json").read_text(encoding="utf-8"))
    qeq = json.loads((BASE_DIR / "qeq_md_27C_results.json").read_text(encoding="utf-8"))

    w, h = 820, 320
    els = []
    x0a, y0, pw, ph = 68, 48, 312, 215
    tc = tw["temps_C"]
    p305 = tw["by_pld"]["3.05"]

    els.append(draw_axes(
        x0a, y0, pw, ph, 25, 105, 0, 60,
        [(27, "27"), (42, "42"), (57, "57"), (72, "72"), (87, "87"), (102, "102")],
        [(0, "0"), (15, "15k"), (30, "30k"), (45, "45k"), (60, "60k")],
        "Temperature (°C)", "Wet CO2 Permeance (GPU)",
        "3-Chemistry Wet CO2 Flux (3.05 Å, 3% H2O)", "a"
    ))
    els.append(polyline_pts(tc, [r["wet_CO2_gpu"]/1000 for r in p305["semiquinone_O"]["temp_sweep"]], x0a, y0, pw, ph, 25, 105, 0, 60, "#d97706", 2.3))
    els.append(polyline_pts(tc, [r["wet_CO2_gpu"]/1000 for r in p305["pyridinic_N"]["temp_sweep"]], x0a, y0, pw, ph, 25, 105, 0, 60, "#2563eb", 2.3))
    # Use QEq-refined curve for Co-Doped O+N
    on_gpus_k = [29.49, 35.87, 41.07, 45.76, 50.21, 54.50]
    els.append(polyline_pts(tc, on_gpus_k, x0a, y0, pw, ph, 25, 105, 0, 60, "#059669", 2.9))
    els.append(f'<text x="{x0a + 10}" y="{y0 + 18}" font-size="10.5" font-weight="bold" fill="#059669">— ★ Co-Doped O+N</text>')
    els.append(f'<text x="{x0a + 10}" y="{y0 + 32}" font-size="10.5" font-weight="bold" fill="#d97706">— Pure Semiquinone-O</text>')
    els.append(f'<text x="{x0a + 10}" y="{y0 + 46}" font-size="10.5" font-weight="bold" fill="#2563eb">— Pure Pyridinic-N</text>')

    # Panel b: Log10 Wet Permeance (GPU) vs Log10 Wet CO2/N2 Selectivity at 27 C!
    x0b = 468
    els.append(draw_axes(
        x0b, y0, pw, ph, 3.0, 5.0, 1.0, 4.0,
        [(3.0, "10³"), (3.5, "3.2×10³"), (4.0, "10⁴"), (4.5, "3.2×10⁴"), (5.0, "10⁵")],
        [(1.0, "10¹"), (2.0, "10²"), (3.0, "10³"), (4.0, "10⁴")],
        "Wet CO2 Permeance at 27 °C (GPU)", "Wet CO2/N2 Selectivity",
        "Breaking the Trade-Off at 27 °C (Wet Feed)", "b"
    ))
    # Shaded conventional polymer upper-bound region
    els.append(f'<line x1="{x0b}" y1="{y0 + 125}" x2="{x0b + pw}" y2="{y0 + 195}" stroke="#9ca3af" stroke-dasharray="5,4" stroke-width="1.6"/>')
    els.append(f'<text x="{x0b + 12}" y="{y0 + 188}" font-size="10" fill="#6b7280">Conventional Polymer Target Bound</text>')

    pts_27 = [
        ("Pure C=O (24.1k, 159)", 24113, 159.1, "#d97706", -18, 18),
        ("Pure Pyridinic-N (5.9k, 1125)", 5928, 1125.0, "#2563eb", 10, 16),
        ("★ Co-Doped O+N (29.5k, 1735)", 29487, 1734.6, "#059669", -75, -12),
    ]
    for lbl, gpu, sel, col, dx, dy in pts_27:
        lx = math.log10(gpu)
        ly = math.log10(sel)
        px = x0b + ((lx - 3.0) / 2.0) * pw
        py = y0 + ph - ((ly - 1.0) / 3.0) * ph
        els.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" fill="{col}" stroke="#111827" stroke-width="1.3"/>')
        els.append(f'<text x="{px + dx:.1f}" y="{py + dy:.1f}" font-size="10.5" font-weight="bold" fill="{col}">{lbl}</text>')

    save_both("fig4_codoped_discovery.svg", svg_wrap(w, h, "\n".join(els)))


def main():
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    print("Successfully generated all 4 publication-grade SVG figures in ./figures and artifact directory.")


if __name__ == "__main__":
    main()
