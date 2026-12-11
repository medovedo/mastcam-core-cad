# mastcam-core-cad

Parametric CAD model for a weatherproof, marine-grade masthead camera enclosure built in Python with [`build123d`](https://build123d.readthedocs.io/) (OpenCASCADE B-Rep) and [`ocp_vscode`](https://github.com/bernhard-42/vscode-ocp-cad-viewer).

Designed for a cruising sailboat, the enclosure houses a dual-sensor night-vision camera system (thermal + low-light optical) together with a Raspberry Pi 4 Model B acting as a PoE-powered dual-stream capture node (video fusion happens below deck).

## Target Hardware

| Component | Model / Spec | Role |
| --- | --- | --- |
| Compute node | Raspberry Pi 4 Model B (`85 × 56 mm`) | Dual-stream capture node; passively cooled via aluminum spacer block + thermal pad to baseplate |
| Power & data | Decased 5 V / 3 A PoE splitter (`55 × 28 × 15 mm`) | Single Cat6/Cat7 PoE cable entry from underside |
| Optical camera (lower) | Arducam B0498 (IMX585, USB-C) + LN043 8 mm F1.6 C-Mount lens (`Ø 39 × 41 mm`) | Low-light optical stream (`~70° × 43°` FOV) behind `Ø 52 × 2 mm` AR-coated glass |
| Thermal camera (upper) | TOPDON TC001 (rotated 90° portrait, `71 × 42 × 14 mm`) | LWIR thermal stream (`56° × 42°` FOV) behind `Ø 25 × 2 mm` ZnSe/Germanium window |

Both cameras are aligned strictly parallel along the forward `+Y` axis with `74.0 mm` vertical center-to-center spacing (`72–75 mm` spec).

## Mechanical Architecture

All dimensions, tolerances, O-ring grooves, and fastener specs are centralized in [`src/params.py`](src/params.py) (millimeters and degrees).

1. **Aluminum Baseplate (`src/baseplate.py`)** — CNC-machined seawater-resistant aluminum (`EN AW-5754 / AlMg3`), `Ø 150 × 6 mm`, with:
   - Underside penetrations for an M16 IP68 cable gland and M12 IP68 ePTFE pressure-equalization vent.
   - `6×` M4 through-holes (`Ø 142 mm` BCD) into housing flange heat-set inserts.
   - `4×` M4 blind tapped holes (`Ø 90 mm` BCD) for the internal sled.
   - `4×` M6 underside blind tapped holes (`50 × 50 mm` pattern) for an external mast bracket.
2. **Outer Housing (`src/housing.py`)** — 3D-printed white ASA shell (`OD 136 mm`, `ID 128 mm`, `4 mm` wall, `238 mm` total height including flattened elliptical dome) designed for upright, support-free printing (`≤ 45°` internal overhangs):
   - Flared `Ø 150 × 10 mm` bottom flange with base O-ring face-seal groove (`128 × 2.5 mm` O-ring, ~22% compression) and `6×` Ruthex M4 brass heat-set insert bores.
   - Planar vertical `+Y` front face (`~71 mm` wide) with stepped window pockets, O-ring grooves (`44 × 2 mm` optical, `18 × 2 mm` thermal), and `4×` Ruthex M3 insert bores per window.
   - Integrated `15 mm` rain/sun visor angled upward at `45°` to clear the thermal FOV.
3. **Window Clamp Rings (`src/clamp_rings.py`)** — Two 3D-printed ASA bezels (`Ø 52 mm` optical and `Ø 25 mm` thermal) with centering rear spigots and `45°` outward-chamfered apertures to prevent FOV clipping.
4. **Full Assembly & Verification (`src/assembly.py`)** — Combines enclosure parts, glazing, seated O-rings, hardware dummy envelopes (Pi 4 B, thermal block, PoE splitter, desiccant pack, cable gland/vent locknuts, cameras), and FOV cones (`70° × 43°` optical, `56° × 42°` thermal).

> **Planned modules** (see [`SPEC.md`](SPEC.md)):
> - `src/inner_sled.py` — Removable 2-tier internal mounting sled bolted to the baseplate.
> - `src/export.py` — Automated STEP/DXF (baseplate) and 3MF/STL (3D-printed parts) export to `out/`.

## Repository Structure

```text
mastcam-core-cad/
├── README.md
├── SPEC.md               # Full mechanical & hardware CAD specification
├── pyproject.toml        # Project metadata & dependencies (build123d, ocp-vscode)
├── src/
│   ├── __init__.py
│   ├── params.py         # Central dimensions, tolerances, O-ring & insert specs
│   ├── baseplate.py      # Part 1: CNC aluminum baseplate
│   ├── housing.py        # Part 2: 3D-printed ASA outer housing & visor
│   ├── clamp_rings.py    # Part 3: Optical & thermal window clamp rings
│   └── assembly.py       # Full assembly, hardware dummies, checks & 3D preview
└── out/                  # Generated renders / CAD exports (gitignored)
```

## Setup & Usage

Requires **Python 3.11+**.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Run Verification & 3D Preview

Run the assembly script to execute all geometry and clearance checks:

```bash
python -m src.assembly
```

This runs five automated checks:
1. **B-Rep validity** on all solids and FOV cones.
2. **Pairwise rigid-body interference** across all enclosure parts, seals, glazing, and hardware dummies.
3. **FOV obstruction** verifying zero clipping of both optical (`70° × 43°`) and thermal (`56° × 42°`) cones by the housing, clamp rings, or visor.
4. **Vertical slip-over assembly** verifying the outer shell slides cleanly over internal hardware from `dz = +10 mm` to `+180 mm`.
5. **Engineering clearances** (total height, camera pitch, lens-to-glass gap, wall clearance, and visor margin).

If the **OCP CAD Viewer** extension (`ocp_vscode`) is running in VS Code (`127.0.0.1:3939`), the script automatically pushes the full color-coded assembly with a translucent housing and FOV cones for interactive inspection.

To run verification headlessly without connecting to `ocp_vscode`:

```bash
python -m src.assembly --check-only
```

## Specification

For full design rationale, tolerances, hardware dimensions, and planned deliverables, see [`SPEC.md`](SPEC.md).
