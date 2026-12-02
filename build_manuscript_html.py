"""
Builds a publication-styled, print-optimized academic HTML manuscript with all 4
vector SVG figures embedded inline, ready for headless Chrome/Edge vector PDF export.
"""

from pathlib import Path

BASE_DIR = Path(__file__).parent
FIG_DIR = BASE_DIR / "figures"
MAN_DIR = BASE_DIR / "manuscript"
MAN_DIR.mkdir(exist_ok=True)


def load_svg(name: str) -> str:
    txt = (FIG_DIR / name).read_text(encoding="utf-8")
    # Make SVG responsive to 100% container width for crisp vector PDF scaling
    txt = txt.replace('width="820" height="300"', 'style="width:100%;height:auto;display:block;')
    txt = txt.replace('width="820" height="320"', 'style="width:100%;height:auto;display:block;')
    txt = txt.replace('style="background:#ffffff;', '')
    return txt


def main():
    f1 = (FIG_DIR / "fig1_pore_architectures.svg").read_text(encoding="utf-8").replace('width="820" height="300"', 'style="width:100%;height:auto;"')
    f2 = (FIG_DIR / "fig2_pmf_decomposition.svg").read_text(encoding="utf-8").replace('width="820" height="320"', 'style="width:100%;height:auto;"')
    f3 = (FIG_DIR / "fig3_humidity_unpinning.svg").read_text(encoding="utf-8").replace('width="820" height="320"', 'style="width:100%;height:auto;"')
    f4 = (FIG_DIR / "fig4_codoped_discovery.svg").read_text(encoding="utf-8").replace('width="820" height="320"', 'style="width:100%;height:auto;"')

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Breaking the Moisture-Permeance Trade-Off in Nanoporous Graphene</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 18mm 18mm 18mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 10.5pt;
    line-height: 1.48;
    color: #111827;
    margin: 0;
    padding: 0;
    background: #ffffff;
  }}
  .header-banner {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 8.5pt;
    font-weight: bold;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #059669;
    border-bottom: 2px solid #059669;
    padding-bottom: 4px;
    margin-bottom: 12px;
  }}
  h1 {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 17.5pt;
    line-height: 1.22;
    font-weight: 700;
    color: #0f172a;
    margin: 0 0 8px 0;
  }}
  .authors {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 10pt;
    color: #334155;
    margin-bottom: 14px;
  }}
  .abstract-box {{
    background: #f8fafc;
    border-left: 3.5px solid #0f172a;
    padding: 10px 14px;
    margin-bottom: 16px;
    font-size: 9.8pt;
    line-height: 1.44;
    text-align: justify;
  }}
  .abstract-box strong.title {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 9.5pt;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: block;
    margin-bottom: 4px;
  }}
  h2 {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 12.5pt;
    font-weight: 700;
    color: #0f172a;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 3px;
    margin: 18px 0 8px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 10.8pt;
    font-weight: 700;
    color: #1e293b;
    margin: 13px 0 5px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 9px 0;
    text-align: justify;
  }}
  .fig-block {{
    margin: 14px 0;
    padding: 8px 10px;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    background: #ffffff;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  .fig-caption {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 8.8pt;
    line-height: 1.38;
    color: #334155;
    margin-top: 6px;
    text-align: justify;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-family: Arial, Helvetica, sans-serif;
    font-size: 8.8pt;
    page-break-inside: avoid;
    break-inside: avoid;
  }}
  caption {{
    font-weight: bold;
    text-align: left;
    margin-bottom: 5px;
    font-size: 9.2pt;
    color: #0f172a;
  }}
  th {{
    border-top: 1.8px solid #0f172a;
    border-bottom: 1.2px solid #334155;
    padding: 5px 6px;
    text-align: center;
    background: #f8fafc;
    font-weight: 700;
  }}
  th:first-child, td:first-child {{ text-align: left; }}
  td {{
    padding: 5px 6px;
    border-bottom: 1px solid #e2e8f0;
    text-align: center;
  }}
  tr:last-child td {{
    border-bottom: 1.8px solid #0f172a;
  }}
  .highlight-row td {{
    background: #ecfdf5;
    font-weight: 700;
    color: #065f46;
  }}
  .eq {{
    font-family: 'Cambria Math', Georgia, serif;
    text-align: center;
    margin: 10px 0;
    font-size: 10.5pt;
    font-style: italic;
  }}
  ol.refs {{
    font-size: 8.8pt;
    line-height: 1.36;
    padding-left: 18px;
    margin-top: 6px;
  }}
  ol.refs li {{
    margin-bottom: 3.5px;
  }}
  .note-box {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 8.5pt;
    background: #fffbeb;
    border: 1px solid #fde68a;
    padding: 8px 10px;
    border-radius: 5px;
    margin-top: 12px;
    color: #78350f;
  }}
</style>
</head>
<body>

<div class="header-banner">Computational Article Preprint &middot; Statistical Mechanics &amp; Nanoporous 2D Membranes</div>

<h1>Breaking the Moisture&ndash;Permeance Trade-Off in Nanoporous Graphene via Alternating Oxygen&ndash;Nitrogen Janus Rim Gating</h1>

<div class="authors">
  <strong>Dinesh Kumar</strong><sup>1,*</sup><br/>
  <span><sup>1</sup>Department of Chemical Engineering, Indian Institute of Science (IISc), Bengaluru 560012, India</span><br/>
  <span style="font-size:9.2pt;color:#047857;"><sup>*</sup>Corresponding author: <a href="mailto:kdinesh@iisc.ac.in" style="color:#047857;text-decoration:none;">kdinesh@iisc.ac.in</a> &middot; ORCID: <a href="https://orcid.org/0000-0003-0820-9100" style="color:#047857;text-decoration:none;">0000-0003-0820-9100</a> &middot; DOI: <a href="https://doi.org/10.5281/zenodo.24761158" style="color:#047857;text-decoration:none;">10.5281/zenodo.24761158</a></span>
</div>

<div class="abstract-box">
  <strong class="title">Abstract</strong>
  Atomically thin, nanoporous single-layer graphene membranes promise transformative energy reductions for post-combustion CO<sub>2</sub>/N<sub>2</sub> capture. Recent work revealed that exocyclic semiquinone (C=O) pore rims dynamically flex out of plane to gate CO<sub>2</sub> selectively in dry gas, while endocyclic pyridinic-nitrogen (C&ndash;N=C) rims achieve high CO<sub>2</sub> affinity. However, industrial flue gas contains 3&ndash;15 mol% water vapor, whose atomic-scale impact on dynamically gated sub-3.6 &Aring; graphene pores remains unknown. Here, using coupled orientation-resolved Boltzmann free-energy integration, DFT-parameterized charge equilibration (QEq), Langevin rim dynamics, and transition-state theory across ternary CO<sub>2</sub>/N<sub>2</sub>/H<sub>2</sub>O feeds (300&ndash;375 K), we uncover a pronounced <em>moisture&ndash;flexibility trade-off</em>: adjacent C=O flaps chelate H<sub>2</sub>O strongly (&minus;59.3 to &minus;62.3 kJ mol<sup>&minus;1</sup>), pinning 59&ndash;84% of pores shut at 27 &deg;C before thermally unpinning above 70 &deg;C, whereas stiff in-plane pyridinic-N rings resist moisture (99.8% unpinned) at the expense of 4&times; lower CO<sub>2</sub> flux. We resolve this trade-off via an <strong>alternating co-doped O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N Janus pore</strong> that disrupts dual-carbonyl water clamping (88.2% unpinned at 27 &deg;C) while retaining three flexible C=O hinges&mdash;simultaneously surpassing both pure chemistries in wet CO<sub>2</sub> permeance (29,487 GPU) and CO<sub>2</sub>/N<sub>2</sub> selectivity (1,735).
</div>

<h2>1. Introduction</h2>
<p>
  Capturing carbon dioxide (CO<sub>2</sub>) from stationary industrial point sources&mdash;including power plants, cement kilns, and steel mills&mdash;is indispensable for deep decarbonization<sup>1,2</sup>. Because post-combustion flue gas exits near atmospheric pressure (1 bar) at 45&ndash;90 &deg;C with dilute CO<sub>2</sub> partial pressures (4&ndash;20 mol% CO<sub>2</sub>, 70&ndash;80 mol% N<sub>2</sub>, and 5&ndash;15 mol% H<sub>2</sub>O), pressure-driven membrane separation is economically competitive against thermal amine scrubbing ($60&ndash;100 ton<sup>&minus;1</sup>) only when membranes exceed 1,000&ndash;3,000 GPU CO<sub>2</sub> permeance with CO<sub>2</sub>/N<sub>2</sub> selectivity above 20&ndash;50, driving capture costs down to $25&ndash;50 ton<sup>&minus;1</sup> CO<sub>2</sub><sup>3,4</sup>.
</p>
<p>
  While stacked two-dimensional graphene oxide (GO) laminates<sup>5&ndash;9</sup> and mixed-matrix membranes<sup>10</sup> rely on tortuous interlayer galleries sensitive to hydration swelling, nanoporous single-layer graphene (PG) reduces barrier thickness to a single carbon atom (0.34 nm), offering the ultimate physical limit of permeance<sup>11&ndash;14</sup>. Crack-free nanoporous-carbon-assisted transfer<sup>13</sup>, selective polymer defect masking<sup>14</sup>, 50 cm<sup>2</sup> cross-flow module engineering<sup>15</sup>, and room-temperature micro-channel ozone (O<sub>3</sub>) etching<sup>16</sup> have lifted experimental single-sheet CO<sub>2</sub> permeances to 1,000&ndash;10,420 GPU<sup>4,15,16</sup>. Two rim chemistries dominate scalable synthesis: (i) <strong>semiquinone-oxygen (C=O)</strong> rims formed directly during O<sub>3</sub> vacancy etching<sup>15&ndash;17</sup>, and (ii) <strong>pyridinic-nitrogen (C&ndash;N=C)</strong> rims formed via room-temperature NH<sub>3</sub> exposure on O<sub>3</sub>-etched graphene<sup>4</sup>.
</p>
<p>
  Recently, Bondaz et al.<sup>17</sup> overturned classic rigid-sieve models<sup>11,18&ndash;20</sup> by demonstrating that exocyclic C=O groups undergo large out-of-plane dynamic fluctuations that unlock CO<sub>2</sub> permeation across nominally impermeable pores while suppressing effusive N<sub>2</sub> leakage&mdash;yet modeled exclusively dry gas. Conversely, prior MD studies of water on porous graphene (Gu et al.<sup>21</sup>) examined only wide (10&ndash;30 &Aring;), rigid pores. Here we bridge this gap across ternary wet flue gas (CO<sub>2</sub>/N<sub>2</sub>/H<sub>2</sub>O, 300&ndash;375 K) for pure semiquinone-O (<code>O6</code>), pure pyridinic-N (<code>N6</code>), and an alternating co-doped <code>O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N</code> Janus rim (<strong>Fig. 1</strong>).
</p>

<div class="fig-block">
  {f1}
  <div class="fig-caption">
    <strong>Fig. 1 | Atomic pore-rim architectures and H<sub>2</sub>O chelation modes.</strong> <strong>a</strong>, Pure semiquinone-O (<code>O6</code>) rim where two adjacent protruding exocyclic C=O flaps (<em>L</em> = 1.23 &Aring;) clamp a bridging H<sub>2</sub>O molecule (&minus;59.3 kJ mol<sup>&minus;1</sup> at PLD<sub>0</sub> = 3.05 &Aring;). <strong>b</strong>, Pure endocyclic pyridinic-N (<code>N6</code>) rim where nitrogen atoms sit flush inside the stiff aromatic ring (&minus;42.9 kJ mol<sup>&minus;1</sup>). <strong>c</strong>, Proposed alternating co-doped <code>O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N</code> Janus rim breaking up adjacent C=O water clamps while preserving three flexible C=O hinges.
  </div>
</div>

<h2>2. Results</h2>

<h3>2.1 Dry Dynamic Gating and Electrostatic&ndash;Steric Barrier Decomposition</h3>
<p>
  Evaluating 1D orientation-and-rim-integrated Potentials of Mean Force <em>W</em>(<em>z</em>) across PLD<sub>0</sub> = 2.65&ndash;3.40 &Aring; at 300 K reproduces the core dynamic gating physics of oxidized graphene<sup>17</sup> (<strong>Fig. 2a</strong>). At PLD<sub>0</sub> = 2.65 &Aring; (&lt; 3.30 &Aring; kinetic diameter of CO<sub>2</sub>), a planar rigid rim imposes a 38.10 kJ mol<sup>&minus;1</sup> barrier on CO<sub>2</sub> (0.01 GPU, impermeable). Allowing out-of-plane C=O wagging (<em>K</em><sub>tilt</sub> = 20.0 kJ mol<sup>&minus;1</sup> rad<sup>&minus;2</sup>) slashes &Delta;<em>W</em><sub>CO2</sub> to 13.40 kJ mol<sup>&minus;1</sup> (284.4 GPU) while keeping N<sub>2</sub> blocked at 41.92 kJ mol<sup>&minus;1</sup>.
</p>
<p>
  Sequential energy decomposition at PLD<sub>0</sub> = 2.80 &Aring; (<strong>Fig. 2b</strong>) isolates three synergistic effects: (1) pure Lennard-Jones sterics block both gases (+29.72 kJ mol<sup>&minus;1</sup> for CO<sub>2</sub>; +62.52 kJ mol<sup>&minus;1</sup> for N<sub>2</sub>); (2) activating quadrupole electrostatics aligns O<sup>&minus;0.35</sup>=C<sup>+0.70</sup>=O<sup>&minus;0.35</sup> axially inside the negative C=O<sup>&minus;0.46</sup> ring, stabilizing <em>z</em> = 0 by &minus;49.9 kJ mol<sup>&minus;1</sup> (down to &minus;33.61 kJ mol<sup>&minus;1</sup>) while tumbling N<sub>2</sub> remains at +44.93 kJ mol<sup>&minus;1</sup>; and (3) cooperative C=O flexing collapses CO<sub>2</sub>'s entry shoulder from 21.82 to 0.63 kJ mol<sup>&minus;1</sup> while N<sub>2</sub> faces 21.74 kJ mol<sup>&minus;1</sup>.
</p>

<div class="fig-block">
  {f2}
  <div class="fig-caption">
    <strong>Fig. 2 | Dry-gas dynamic gating and 3-stage barrier decomposition at 300 K.</strong> <strong>a</strong>, Comparison of rigid (dashed) versus dynamic (solid) free-energy profiles <em>W</em>(<em>z</em>) for CO<sub>2</sub> and N<sub>2</sub> across a sub-3 &Aring; semiquinone pore (PLD<sub>0</sub> = 2.65 &Aring;). <strong>b</strong>, Stepwise isolation of steric repulsion, quadrupole&ndash;carbonyl attraction, and dynamic C=O out-of-plane flexing for CO<sub>2</sub> at PLD<sub>0</sub> = 2.80 &Aring;.
  </div>
</div>

<h3>2.2 Humid H-Bond Gate Pinning and Stack-Temperature Unpinning</h3>
<p>
  In ternary wet flue gas (14.5 mol% CO<sub>2</sub>, 82.5 mol% N<sub>2</sub>, 3.0 mol% H<sub>2</sub>O at 1 bar, corresponding to 85% RH at 27 &deg;C), a single H-bonded H<sub>2</sub>O molecule tethers two adjacent C=O groups and narrows the aperture, raising &Delta;<em>W</em><sub>CO2</sub> at PLD<sub>0</sub> = 2.80 &Aring; from 1.19 to 34.40 kJ mol<sup>&minus;1</sup> even after accounting for thermal radial water recoil (<strong>Fig. 3a</strong>). Grand-canonical hydration equilibrium pins 83.9% of 2.80 &Aring; pores at 27 &deg;C, cutting ensemble CO<sub>2</sub> permeance to 6,100 GPU (16.1% of dry flux). However, heating the wet stream to realistic post-combustion stack temperatures (57&ndash;87 &deg;C) drives exothermic water desorption, recovering 67.7% (57 &deg;C), 85.0% (72 &deg;C, 47,474 GPU), and 93.4% (87 &deg;C, 52,202 GPU) of dry CO<sub>2</sub> flux while maintaining CO<sub>2</sub>/N<sub>2</sub> selectivity above 2,495 (<strong>Fig. 3b</strong>).
</p>

<div class="fig-block">
  {f3}
  <div class="fig-caption">
    <strong>Fig. 3 | Moisture-induced H-bond gate pinning and thermal recovery.</strong> <strong>a</strong>, Free-energy barrier elevation upon single-water H-bond bridging (<em>n</em><sub>H2O</sub> = 1) versus unpinned dry state (<em>n</em><sub>H2O</sub> = 0) at PLD<sub>0</sub> = 2.80 &Aring;. <strong>b</strong>, Van 't Hoff thermal unpinning curves across 27&ndash;102 &deg;C in 3.0 mol% H<sub>2</sub>O ternary flue gas for PLD<sub>0</sub> = 2.80, 3.15, and 3.40 &Aring;.
  </div>
</div>

<h3>2.3 Synergistic Co-Doped O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N Janus Gate</h3>
<p>
  For ambient or cooled wet gas streams (20&ndash;35 &deg;C), comparing pure <code>O6</code> against pure <code>N6</code> at PLD<sub>0</sub> = 3.05 &Aring; reveals a stark trade-off (<strong>Table 1</strong>, <strong>Fig. 4</strong>): endocyclic <code>N6</code> binds H<sub>2</sub>O 16.5 kJ mol<sup>&minus;1</sup> more weakly (&minus;42.85 kJ mol<sup>&minus;1</sup>), remaining 99.8% unpinned at 27 &deg;C with high selectivity (1,125), yet its stiff aromatic ring (<em>K</em><sub>tilt</sub> = 85 kJ mol<sup>&minus;1</sup> rad<sup>&minus;2</sup>, &theta;<sub>rms</sub> = 8.1&deg;) caps wet CO<sub>2</sub> flux at 5,928 GPU. Conversely, pure <code>O6</code> loses 58.9% of its pores to H<sub>2</sub>O pinning at 27 &deg;C and leaks N<sub>2</sub> via wide symmetric splaying (&theta;<sub>rms</sub> = 13.7&deg;, selectivity 159.1).
</p>
<p>
  Alternating exocyclic C=O and endocyclic pyridinic-N around the same rim (<code>O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N</code>) introduces a 0.51 &Aring; radial step between neighbors while QEq charge equilibration reveals +9.2% inductive charge concentration on the three carbonyl oxygens. This breaks the dual-carbonyl H<sub>2</sub>O clamp (<em>E</em><sub>bind</sub> = &minus;53.50 kJ mol<sup>&minus;1</sup>, lifting unpinned pores at 27 &deg;C to 88.2%) while preserving three flexible C=O hinges for CO<sub>2</sub> dilation and three stiff N anchors against N<sub>2</sub> splaying&mdash;simultaneously achieving the highest wet CO<sub>2</sub> flux (<strong>29,487 GPU</strong>) and highest CO<sub>2</sub>/N<sub>2</sub> selectivity (<strong>1,734.6</strong>) at 27 &deg;C.
</p>

<table>
  <caption>Table 1 | Ternary wet flue-gas performance at 27.0 &deg;C (PLD<sub>0</sub> = 3.05 &Aring;, 14.5% CO<sub>2</sub> / 82.5% N<sub>2</sub> / 3.0% H<sub>2</sub>O, 1 bar).</caption>
  <thead>
    <tr>
      <th>Pore Rim Architecture</th>
      <th>QEq Rim Charge (<em>e</em>)</th>
      <th><em>E</em><sub>bind</sub>(H<sub>2</sub>O) (kJ mol<sup>&minus;1</sup>)</th>
      <th>Unpinned (27 &deg;C)</th>
      <th>&theta;<sub>rms</sub></th>
      <th>Wet CO<sub>2</sub> Flux (GPU)*</th>
      <th>Wet CO<sub>2</sub>/N<sub>2</sub> Sel.</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Pure Semiquinone-O (<code>O6</code>)</td>
      <td><em>q</em><sub>O</sub> = &minus;0.205</td>
      <td>&minus;59.32</td>
      <td>41.1%</td>
      <td>13.7&deg;</td>
      <td>24,113 (55,000)</td>
      <td>159.1</td>
    </tr>
    <tr>
      <td>Pure Pyridinic-N (<code>N6</code>)</td>
      <td><em>q</em><sub>N</sub> = &minus;0.151</td>
      <td>&minus;42.85</td>
      <td>99.8%</td>
      <td>8.1&deg;</td>
      <td>5,928 (14,002)</td>
      <td>1,125.0</td>
    </tr>
    <tr class="highlight-row">
      <td>Co-Doped Janus (<code>O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N</code>)</td>
      <td><em>q</em><sub>O</sub> = &minus;0.224, <em>q</em><sub>N</sub> = &minus;0.148</td>
      <td>&minus;53.50</td>
      <td>88.2%</td>
      <td>8.8&deg;</td>
      <td>29,487 (67,906)</td>
      <td>1,734.6</td>
    </tr>
  </tbody>
</table>

<div class="fig-block">
  {f4}
  <div class="fig-caption">
    <strong>Fig. 4 | Synergistic performance of the co-doped O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N Janus pore in wet flue gas.</strong> <strong>a</strong>, Wet CO<sub>2</sub> permeance across 27&ndash;102 &deg;C at PLD<sub>0</sub> = 3.05 &Aring; (3.0 mol% H<sub>2</sub>O). <strong>b</strong>, Room-temperature (27 &deg;C) wet CO<sub>2</sub>/N<sub>2</sub> selectivity versus CO<sub>2</sub> permeance, demonstrating simultaneous enhancement over both pure parent rims. *Values reported at &rho;<sub>pore</sub> = 1.5 &times; 10<sup>16</sup> m<sup>&minus;2</sup> with baseline &kappa; = 0.42 (parentheses: Langevin Bennett&ndash;Chandler &kappa;<sub>BC</sub>).
  </div>
</div>

<h2>3. Discussion &amp; Experimental Realization</h2>
<p>
  Because room-temperature NH<sub>3</sub> doping of O<sub>3</sub>-etched graphene substitutes oxidized carbonyl edges progressively<sup>4</sup>, controlled sub-stoichiometric NH<sub>3</sub> dosing (targeting N 1<em>s</em> / O 1<em>s</em> XPS ratios near 1:1) provides an immediate experimental route to synthesize co-doped Janus <code>O&ndash;N</code> membranes. For hot uncooled stack gases (70&ndash;90 &deg;C), neat O<sub>3</sub>-etched C=O membranes already recover &gt;85&ndash;95% of dry CO<sub>2</sub> flux via thermal unpinning; for ambient or cooled wet gas (20&ndash;40 &deg;C), co-doped <code>O&ndash;N</code> rims maximize both permeance and selectivity without upstream dehydration.
</p>

<h2>4. Methods</h2>
<p>
  Periodic 19.68 &times; 34.08 &Aring; graphene supercells (250&ndash;258 atoms) were functionalized as <code>O6</code>, <code>N6</code>, and alternating <code>O&ndash;N&ndash;O&ndash;N&ndash;O&ndash;N</code> vacancies. Inductive charge shifts were solved via Rapp&eacute;&ndash;Goddard DFT chemical-potential equalization (&mu;<sub><em>i</em></sub> = &chi;<sub><em>i</em></sub><sup>0</sup> + &eta;<sub><em>i</em></sub><em>Q</em><sub><em>i</em></sub> + &sum;<sub><em>j</em>&ne;<em>i</em></sub> <em>J</em><sub><em>ij</em></sub><sup>scr</sup><em>Q</em><sub><em>j</em></sub> = &mu;<sub>eq</sub>). Nonbonded interactions combined OPLS-AA rim parameters with rigid 3-site TraPPE CO<sub>2</sub>/N<sub>2</sub> and SPC/E H<sub>2</sub>O models. Coupled 1D PMFs were integrated over molecular polar/azimuthal orientations (&alpha;, &phi;), thermal rim tilts {{&theta;<sub><em>k</em></sub>}}, and radial H<sub>2</sub>O recoil poses:
</p>
<div class="eq">
  W(z) = &minus;RT ln &lang; &int; exp(&minus;[U<sub>w&ndash;host</sub> + U<sub>gas&ndash;host</sub>(z,&alpha;,&theta;) + U<sub>gas&ndash;w</sub>(z,&alpha;)] / RT) sin &alpha; d&alpha; &rang;<sub>&theta;, r<sub>w</sub></sub>
</div>
<p>
  Permeances (GPU) were evaluated via Transition-State Theory across grand-canonical hydration probabilities <em>P</em>(<em>n</em><sub>H2O</sub> = 0,1,2 | <em>T</em>, <em>P</em><sub>H2O</sub>) alongside 2,500-step 3D Langevin rim trajectories and Bennett&ndash;Chandler recrossing transmission calculations at 300.15 K.
</p>

<div class="note-box">
  <strong>Scope &amp; AI-Assistance Disclosure Template:</strong> Analytical statistical-mechanical integration, QEq charge equilibration, Langevin MD scripts, figure generation, and manuscript drafting were assisted by Google Antigravity AI and verified by the human author. This study presents an analytical/semi-classical statistical-mechanics and Langevin TST model; Quantum ESPRESSO PBE-D3 and 49-window all-atom LAMMPS Umbrella-Sampling input decks are included in the repository for cluster-scale trajectory validation.
</div>

<h2>References</h2>
<ol class="refs">
  <li>Sholl, D. S. &amp; Lively, R. P. Seven chemical separations to change the world. <em>Nature</em> <strong>532</strong>, 435&ndash;437 (2016).</li>
  <li>Merkel, T. C., Lin, H., Wei, X. &amp; Baker, R. Power plant post-combustion carbon dioxide capture: An opportunity for membranes. <em>J. Membr. Sci.</em> <strong>359</strong>, 126&ndash;139 (2010).</li>
  <li>Micari, M., Dakhchoune, M. &amp; Agrawal, K. V. Techno-economic assessment of postcombustion carbon capture using high-performance nanoporous single-layer graphene membranes. <em>J. Membr. Sci.</em> <strong>624</strong>, 119103 (2021).</li>
  <li>Hsu, K.-J. et al. Graphene membranes with pyridinic nitrogen at pore edges for high-performance CO<sub>2</sub> capture. <em>Nat. Energy</em> <strong>9</strong>, 964&ndash;974 (2024).</li>
  <li>Kim, H. W. et al. Selective gas transport through few-layered graphene and graphene oxide membranes. <em>Science</em> <strong>342</strong>, 91&ndash;95 (2013).</li>
  <li>Li, H. et al. Ultrathin, molecular-sieving graphene oxide membranes for selective hydrogen separation. <em>Science</em> <strong>342</strong>, 95&ndash;98 (2013).</li>
  <li>Li, W. et al. Molecular dynamics simulations of CO<sub>2</sub>/N<sub>2</sub> separation through two-dimensional graphene oxide membranes. <em>J. Phys. Chem. C</em> <strong>120</strong>, 26061&ndash;26066 (2016).</li>
  <li>Zhou, F. et al. Ultrathin graphene oxide-based hollow fiber membranes with brush-like CO<sub>2</sub>-philic agent for highly efficient CO<sub>2</sub> capture. <em>Nat. Commun.</em> <strong>8</strong>, 2107 (2017).</li>
  <li>Shen, J. et al. Membranes with fast and selective gas-transport channels of laminar graphene oxide for efficient CO<sub>2</sub> capture. <em>Angew. Chem. Int. Ed.</em> <strong>54</strong>, 578&ndash;582 (2015).</li>
  <li>Li, X. et al. Mechanically robust and highly permselective PEG-PEI-GO/Pebax mixed matrix membranes for CO<sub>2</sub> capture. <em>ACS Appl. Mater. Interfaces</em> <strong>7</strong>, 5528&ndash;5537 (2015).</li>
  <li>Jiang, D.-E., Cooper, V. R. &amp; Dai, S. Porous graphene as the ultimate membrane for gas separation. <em>Nano Lett.</em> <strong>9</strong>, 4019&ndash;4024 (2009).</li>
  <li>Koenig, S. P., Wang, L., Pellegrino, J. &amp; Bunch, J. S. Selective molecular sieving through porous graphene. <em>Nat. Nanotechnol.</em> <strong>7</strong>, 728&ndash;732 (2012).</li>
  <li>Huang, S. et al. Millimeter-scale single-crystalline nanoporous graphene membranes for gas separation. <em>Nat. Commun.</em> <strong>9</strong>, 2632 (2018).</li>
  <li>He, G. et al. High-permeance polymer-functionalized single-layer graphene membranes that surpass the postcombustion carbon capture target. <em>Energy Environ. Sci.</em> <strong>12</strong>, 3305&ndash;3312 (2019).</li>
  <li>Hao, J. et al. Scalable synthesis of CO<sub>2</sub>-selective porous single-layer graphene membranes. <em>Nat. Chem. Eng.</em> (2025).</li>
  <li>Kocaman, C. et al. Scalable room temperature incorporation of CO<sub>2</sub>-selective &aring;ngstr&ouml;m-scale pores in graphene for carbon capture. <em>Nat. Commun.</em> <strong>16</strong> (2025).</li>
  <li>Bondaz, L., Ronghe, A., Ayappa, K. G. &amp; Agrawal, K. V. Gated CO<sub>2</sub> permeation across dynamic graphene pores. <em>Nat. Commun.</em> <strong>16</strong>, 6252 (2025).</li>
  <li>Drahushuk, L. W. &amp; Strano, M. S. Mechanisms of gas permeation through single layer graphene membranes. <em>Langmuir</em> <strong>28</strong>, 16671&ndash;16678 (2012).</li>
  <li>Shan, M. et al. Influence of chemical functionalization on the CO<sub>2</sub>/N<sub>2</sub> separation performance of porous graphene membranes. <em>ACS Nano</em> <strong>6</strong>, 8309&ndash;8315 (2012).</li>
  <li>Wu, T. et al. Fluorine-modified porous graphene as membrane for CO<sub>2</sub>/N<sub>2</sub> separation. <em>J. Phys. Chem. C</em> <strong>118</strong>, 7369&ndash;7376 (2014).</li>
  <li>Gu, Z., Cai, Z., Elmegreen, B., Steiner, M. &amp; Luan, B. How water adsorbed on porous graphene affects CO<sub>2</sub> capture and separation. <em>Chem. Eng. J.</em> <strong>474</strong>, 145778 (2023).</li>
</ol>

</body>
</html>
"""
    out_html = MAN_DIR / "manuscript_print.html"
    out_html.write_text(html, encoding="utf-8")
    print(f"Wrote {out_html} ({out_html.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
