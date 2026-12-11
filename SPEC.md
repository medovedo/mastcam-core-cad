# Mast Camera Enclosure – CAD Specification (`build123d`)

## 1. Project Overview
Design a weatherproof, marine-grade masthead camera enclosure for a cruising sailboat. The enclosure houses a dual-sensor night-vision camera system (thermal + low-light optical) and a Raspberry Pi acting strictly as a dual-stream capture node (video fusion happens below deck).

- **CAD Framework:** Python with `build123d` (B-Rep / OpenCASCADE)
- **3D Visualization:** `ocp_vscode` (`show(...)` for interactive preview and section views)
- **Language Rule:** All source code, filenames, identifiers, and comments MUST be in English.
- **Units:** Millimeters (mm), degrees (°).

---

## 2. Target Hardware & Dimensions
All dimensions below must be parameterized in `params.py` for easy adjustment once hardware is measured in person.

1. **Compute Node: Raspberry Pi 4 Model B**
   - PCB: `85.0 x 56.0 mm`, mounting holes `58.0 x 49.0 mm` (M2.5).
   - Cooling: Passive conduction via a simple aluminum spacer block + thermal pad from SoC directly to the aluminum baseplate.
2. **Power & Data: Compact PoE Splitter (5 V / 3 A)**
   - Decased bare PCB mounted next to/offset from the Pi on standoffs (placeholder footprint: `55.0 x 28.0 x 15.0 mm`).
   - Single Cat6/Cat7 cable entering from the underside.
3. **Optical Camera (Lower Window): Arducam B0498 + LN043 Lens**
   - Sensor PCB (IMX585, USB 3.0 Type-C): `34.0 x 34.0 mm` (mounting pattern parameterized, default `28.0 x 28.0 mm`, M2).
   - Lens (Arducam LN043, 8 mm, F1.6, C-Mount): `Ø 39.0 mm`, length `41.0 mm`, weight `~101 g`.
   - Total depth incl. PCB + 90° USB-C plug: `~72.0 mm`.
   - **Mechanical requirement:** Must include a front cradle/clamp supporting the `Ø 39.0 mm` lens barrel so sea-state vibrations do not load the small PCB.
   - **Optical requirement:** Front lens element must sit `3.0–4.0 mm` behind the protective glass to prevent vignetting at `~70°` horizontal FOV.
4. **Thermal Camera (Upper Window): TOPDON TC001**
   - Mounted **rotated 90° (portrait orientation)** to achieve `56°` horizontal × `42°` vertical FOV.
   - Portrait dimensions: `71.0 mm (H) x 42.0 mm (W) x 14.0 mm (D)`.
   - Uses a 90° angled USB-C extension cable routed toward the back/down to the Pi.
5. **Optical Alignment**
   - Vertical center-to-center spacing between optical and thermal axes: `72.0–75.0 mm`.
   - Both cameras aligned strictly parallel along the forward `+Y` axis.

---

## 3. Mechanical Architecture (4 Modular Parts)

### Part 1: Aluminum Baseplate (`baseplate.py`)
- **Material:** Seawater-resistant aluminum (EN AW-5754 / AlMg3, anodized).
- **Shape:** Circular disc, `Ø 150.0 mm`, thickness `6.0 mm` (parameterized `6.0–8.0 mm`).
- **Underside penetrations:**
  - `1x` M16 (or M20) IP68 cable gland hole (slightly offset from center to clear the Pi).
  - `1x` M12 IP68 ePTFE pressure-equalization vent hole.
- **Fastening:**
  - `6x` M4 through-holes on bolt circle `Ø 142.0 mm` (screwing upward into brass heat-set inserts in the housing flange).
  - `4x` M4 blind/tapped or through mounting holes on an inner bolt circle (e.g., `Ø 90.0 mm`) for the internal sled.
  - Placeholder mounting pattern on the underside for an external mast bracket (parameterized, e.g. `4x M6`).

### Part 2: Outer Housing (`housing.py`)
- **Manufacturing:** 3D printed in **white ASA** (UV & heat resistant).
- **Main Cylinder:** `OD 136.0 mm`, `ID 128.0 mm` (`4.0 mm` wall thickness).
- **Total Height:** `~230.0–240.0 mm` including dome.
- **Bottom Flange:**
  - Flared base matching `Ø 150.0 mm` baseplate, thickness `10.0 mm`.
  - Bottom face features a circular O-ring face-seal groove (e.g. `ID 130.0 mm`, `2.5 mm` cord, ~20–25% compression).
  - `6x` pockets on `Ø 142.0 mm` bolt circle sized for M4 brass heat-set inserts (Ruthex M4: `Ø 5.6 mm` bore).
- **Top Dome:**
  - Flattened elliptical dome (`~45.0–50.0 mm` height) for low windage and clean support-free internal 3D printing.
- **Flat Front Window Face:**
  - Planar vertical face cut/extruded on the `+Y` front of the cylinder, width `~70.0 mm`, inset `~10.0 mm` from cylinder OD.
  - **Upper Aperture (TC001):** Circular step + O-ring groove for a flat **ZnSe/Germanium window (`Ø 25.0 mm x 2.0 mm`)**, sealed with a `22 x 2 mm` O-ring, surrounded by `4x` M3 heat-set insert bores.
  - **Lower Aperture (B0498 + LN043):** Circular step + O-ring groove for a flat **AR-coated protective glass (`Ø 52.0 mm x 2.0 mm`, standard UV filter glass)**, sealed with a `48 x 2 mm` O-ring, surrounded by `4x` M3 heat-set insert bores.
- **Integrated Visor (Rain/Sun Hood):**
  - Small overhang (`~15.0 mm` protrusion) above the upper window, angled upward so it stays completely outside the `42°` vertical FOV of the TC001.

### Part 3: Window Clamp Rings (`clamp_rings.py`)
- Two separate 3D-printed ASA clamping bezels (one for `Ø 25 mm` thermal window, one for `Ø 52 mm` optical glass).
- Each attaches via `4x` M3 stainless screws into the housing's brass heat-set inserts, evenly compressing the glass onto the O-ring.
- Inner opening chamfered outward to prevent any FOV clipping.

### Part 4: Removable Internal Sled (`inner_sled.py`)
- Bolts directly to the aluminum baseplate so the outer ASA shell slips over from the top for easy bench maintenance.
- **Tier 1 (`Z = 0..55 mm`):** Mounting platform for Raspberry Pi 4 B (with cutout for the aluminum thermal block to reach the baseplate), PoE splitter mounts, and a small bay for a silica gel desiccant pack.
- **Tier 2 (`Z = 60..180 mm`):**
  - Lower optical camera mount: PCB standoffs for B0498 + front `Ø 39.0 mm` lens cradle for LN043.
  - Upper thermal camera mount: Form-fitting cradle/clip holding the TOPDON TC001 vertically (90° rotated) with cable routing slot for the 90° USB-C plug.

---

## 4. Repository Structure & Deliverables
Create a clean, modular Python project:

```text
mast-cam-cad/
├── SPEC.md
├── pyproject.toml        # dependencies: build123d, ocp_vscode
├── src/
│   ├── params.py         # ALL dimensions, tolerances, O-ring & insert specs
│   ├── baseplate.py      # Aluminum baseplate
│   ├── housing.py        # ASA cylinder, flat front, dome, visor, O-ring grooves
│   ├── clamp_rings.py    # Optical & thermal window clamp rings
│   ├── inner_sled.py     # Internal 2-tier mount + hardware dummy models
│   ├── assembly.py       # Full assembly + ocp_vscode live preview (translucent housing)
│   └── export.py         # Exports STEP/DXF (baseplate) and 3MF/STL (printed parts)
└── out/                  # Generated export files (gitignored)
```

## 5. Verification & Design Rules
- **3D Printability:** Keep internal overhangs `<= 45°` where possible so the outer housing prints upright with minimal or no internal supports.
- **Hardware Dummies:** Include simple colored bounding-box/cylinder dummy models in `assembly.py` for the Pi 4 B, PoE splitter, B0498+LN043, TC001, and FOV cones (`70° x 43°` optical, `56° x 42°` thermal) to visually verify clearances and zero FOV obstruction.
- **Interference Check:** Provide a quick script or check inside `assembly.py` verifying that printed parts and hardware dummies do not intersect.