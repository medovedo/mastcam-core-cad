"""Central parametric specification for the masthead dual-sensor camera enclosure.

All dimensions are in millimeters (mm) and angles in degrees (deg).

Global coordinate convention:
    - Origin (0, 0, 0): Center of the top mating face of the aluminum baseplate
      (coincident with the bottom mating face of the outer ASA housing).
    - +Y: Forward viewing direction of both cameras.
    - +X: Starboard (right when looking forward along +Y).
    - +Z: Upward toward the top dome.
    - Baseplate occupies Z = [-BASEPLATE_THICKNESS, 0].
    - Housing occupies Z = [0, HOUSING_TOTAL_HEIGHT].
"""

from __future__ import annotations

import math

# =============================================================================
# 1. General Tolerances & Manufacturing Rules
# =============================================================================
PRINT_CLEARANCE = 0.20          # General 3D-print radial clearance (ASA)
SLIDE_CLEARANCE = 0.70          # Clearance between internal hardware and housing wall
FASTENER_CLEARANCE_M2 = 2.4     # M2 through-hole diameter
FASTENER_CLEARANCE_M25 = 2.9    # M2.5 through-hole diameter
FASTENER_CLEARANCE_M3 = 3.4     # M3 through-hole diameter
FASTENER_CLEARANCE_M4 = 4.5     # M4 through-hole diameter
FASTENER_TAP_DRILL_M4 = 3.3     # M4 tap drill diameter (aluminum)
FASTENER_TAP_DRILL_M6 = 5.0     # M6 tap drill diameter (aluminum)

# Ruthex brass heat-set inserts (ASA)
INSERT_M3_BORE_DIA = 4.0        # Ruthex M3 bore diameter
INSERT_M3_BORE_DEPTH = 5.8      # Blind bore depth for Ruthex M3 (5.7 mm insert)
INSERT_M4_BORE_DIA = 5.6        # Ruthex M4 bore diameter
INSERT_M4_BORE_DEPTH = 8.4      # Blind bore depth for Ruthex M4 (8.1 mm insert)

# =============================================================================
# 2. Part 1: Aluminum Baseplate (EN AW-5754 / AlMg3)
# =============================================================================
BASEPLATE_OD = 150.0            # Outer diameter matching housing bottom flange
BASEPLATE_THICKNESS = 6.0       # Parameterized 6.0 - 8.0 mm
BASEPLATE_EDGE_CHAMFER = 0.4    # Small perimeter chamfer (clears M4 screw heads)

# Housing-to-baseplate fastening (6x M4 upward into housing flange inserts)
FLANGE_BOLT_COUNT = 6
FLANGE_BOLT_CIRCLE_DIA = 142.0
FLANGE_BOLT_START_ANGLE = 0.0   # 0, 60, 120, 180, 240, 300 deg (symmetric about YZ)

# Internal sled fastening (4x M4 blind tapped holes from top face)
SLED_BOLT_COUNT = 4
SLED_BOLT_CIRCLE_DIA = 90.0
SLED_BOLT_START_ANGLE = 45.0    # 45, 135, 225, 315 deg
SLED_BOLT_DEPTH = 4.5           # Blind depth in 6.0 mm plate (keeps underside sealed)

# External mast bracket placeholder pattern (4x M6 blind tapped from underside)
MAST_BRACKET_BOLT_COUNT = 4
MAST_BRACKET_SPACING_X = 50.0   # Square pattern (+/-25, +/-25)
MAST_BRACKET_SPACING_Y = 50.0
MAST_BRACKET_BOLT_DEPTH = 4.5   # Blind depth from underside (keeps interior sealed)

# Underside penetrations (IP68 cable gland & ePTFE vent)
CABLE_GLAND_HOLE_DIA = 16.5     # M16 IP68 cable gland clearance hole (or 20.5 for M20)
CABLE_GLAND_POS = (0.0, 37.0)   # Under PoE splitter, clear of Pi & sled bolts
CABLE_GLAND_NUT_OD = 22.0       # Internal locknut envelope (for clearance checks)
CABLE_GLAND_NUT_HEIGHT = 7.0    # Internal protrusion above Z = 0

VENT_HOLE_DIA = 12.2            # M12 IP68 ePTFE pressure-equalization vent hole
VENT_POS = (0.0, -47.0)         # Rear of baseplate, clear of Pi & wall
VENT_NUT_OD = 17.0              # Internal locknut envelope
VENT_NUT_HEIGHT = 6.0           # Internal protrusion above Z = 0

# =============================================================================
# 3. Part 2: Outer Housing (3D-Printed White ASA)
# =============================================================================
HOUSING_OD = 136.0
HOUSING_WALL = 4.0
HOUSING_ID = HOUSING_OD - 2.0 * HOUSING_WALL  # 128.0 mm

HOUSING_CYLINDER_HEIGHT = 192.0 # Height of vertical cylinder before dome starts
HOUSING_DOME_HEIGHT = 46.0      # Flattened elliptical dome height (45 - 50 mm)
HOUSING_TOTAL_HEIGHT = HOUSING_CYLINDER_HEIGHT + HOUSING_DOME_HEIGHT  # 238.0 mm

# Bottom flange
FLANGE_OD = BASEPLATE_OD        # 150.0 mm
FLANGE_THICKNESS = 10.0         # Solid flange height Z = [0, 10]
FLANGE_CHAMFER_HEIGHT = (FLANGE_OD - HOUSING_OD) / 2.0  # 7.0 mm (45 deg transition)

# Slight internal flange thickening at Z = [0, 6] to provide solid inner land
# for the base O-ring groove without encroaching on the sled envelope.
FLANGE_INNER_ID = 124.0
FLANGE_INNER_LIP_HEIGHT = 6.0
FLANGE_INNER_CHAMFER = (HOUSING_ID - FLANGE_INNER_ID) / 2.0  # 2.0 mm (45 deg)

# Base O-ring face-seal groove (static seal for metric 128.0 x 2.5 mm O-ring)
# Compression: (2.5 - 1.95) / 2.5 = 22.0%; Groove fill: ~81%
BASE_ORING_CORD = 2.5
BASE_ORING_ID = 128.0
BASE_ORING_GROOVE_ID = 127.4    # R_in = 63.7 mm (1.7 mm land to FLANGE_INNER_ID)
BASE_ORING_GROOVE_WIDTH = 3.1   # R_out = 66.8 mm (1.4 mm land to M4 insert bore)
BASE_ORING_GROOVE_OD = BASE_ORING_GROOVE_ID + 2.0 * BASE_ORING_GROOVE_WIDTH  # 133.6 mm
BASE_ORING_GROOVE_DEPTH = 1.95  # 22% compression of 2.5 mm cord

# Flat front window face on +Y side
FLAT_FRONT_INSET = 10.0
FLAT_FRONT_Y_OUTER = HOUSING_OD / 2.0 - FLAT_FRONT_INSET  # 58.0 mm
FLAT_FRONT_WALL = 7.0           # Thickened planar wall for glass, O-ring & M3 inserts
FLAT_FRONT_Y_INNER = FLAT_FRONT_Y_OUTER - FLAT_FRONT_WALL  # 51.0 mm
FLAT_FRONT_WIDTH = 2.0 * math.sqrt((HOUSING_OD / 2.0) ** 2 - FLAT_FRONT_Y_OUTER ** 2)  # ~71.0 mm
FLAT_FRONT_Z_START = FLANGE_THICKNESS + FLANGE_CHAMFER_HEIGHT  # 17.0 mm
FLAT_FRONT_RAMP_HEIGHT = 13.0   # >= 45 deg internal transition (64 -> 51 mm = 13 mm)

# Integrated rain/sun visor above upper thermal window
VISOR_PROTRUSION = 15.0         # Forward overhang beyond FLAT_FRONT_Y_OUTER (to Y = 73.0)
VISOR_Z_BASE = 181.0            # Starts 2 mm above thermal clamp ring (Z_top = 179.0)
VISOR_UNDERSIDE_ANGLE = 45.0    # 45 deg upward for support-free printing & FOV clearance
VISOR_TIP_THICKNESS = 4.0       # Vertical front lip thickness at Y = 73.0 mm
VISOR_WIDTH = FLAT_FRONT_WIDTH  # Matches flat front chord (~71.0 mm)

# =============================================================================
# 4. Optical & Thermal Windows + Part 3: Clamp Rings
# =============================================================================
# Vertical alignment (strictly parallel along +Y, centered at X = 0)
OPTICAL_AXIS_Z = 82.0           # Lower window axis (Tier 2)
CAMERA_VERTICAL_SPACING = 74.0  # Spec: 72.0 - 75.0 mm
THERMAL_AXIS_Z = OPTICAL_AXIS_Z + CAMERA_VERTICAL_SPACING  # 156.0 mm

# Shared window glazing & O-ring compression specs
WINDOW_GLASS_THICKNESS = 2.0
WINDOW_POCKET_RADIAL_CLEARANCE = 0.25  # +0.5 mm on diameter for ASA shrinkage
WINDOW_ORING_CORD = 2.0
WINDOW_ORING_GROOVE_DEPTH = 1.55       # 22.5% compression of 2.0 mm cord
WINDOW_ORING_GROOVE_WIDTH = 2.6        # ~78% fill factor
WINDOW_GLASS_SEAT_Y = 54.0             # Glass occupies Y = [54.0, 56.0]; 1.45 mm wall behind O-ring
WINDOW_GLASS_OUTER_Y = WINDOW_GLASS_SEAT_Y + WINDOW_GLASS_THICKNESS  # 56.0 mm
WINDOW_POCKET_DEPTH = FLAT_FRONT_Y_OUTER - WINDOW_GLASS_SEAT_Y       # 4.0 mm total recess
WINDOW_CLAMP_SPIGOT_DEPTH = FLAT_FRONT_Y_OUTER - WINDOW_GLASS_OUTER_Y  # 2.0 mm centering spigot

# Lower Window: Optical AR-coated protective glass (Ø 52.0 x 2.0 mm)
# Sealed with 44 x 2 mm ID O-ring (48 mm OD, matching "48 x 2 mm" spec nominal)
OPTICAL_GLASS_DIA = 52.0
OPTICAL_POCKET_DIA = OPTICAL_GLASS_DIA + 2.0 * WINDOW_POCKET_RADIAL_CLEARANCE  # 52.5 mm
OPTICAL_ORING_ID = 44.0
OPTICAL_ORING_GROOVE_ID = 43.7
OPTICAL_ORING_GROOVE_OD = OPTICAL_ORING_GROOVE_ID + 2.0 * WINDOW_ORING_GROOVE_WIDTH  # 48.9 mm
OPTICAL_THROUGH_BORE_DIA = 41.5        # 1.1 mm inner lip supporting O-ring
OPTICAL_BOLT_COUNT = 4
OPTICAL_BOLT_CIRCLE_DIA = 63.0         # R = 31.5 mm -> bolts at X = +/-22.27 mm (45 deg)
OPTICAL_BOLT_START_ANGLE = 45.0

# Optical clamp ring
OPTICAL_CLAMP_OD = 70.0                # Fits cleanly within 71.0 mm flat face width
OPTICAL_CLAMP_EAR_RADIUS = 4.6         # Local ear radius around M3 bolts at R = 31.5
OPTICAL_CLAMP_FLANGE_THICKNESS = 3.5   # Protrudes Y = [58.0, 61.5]
OPTICAL_CLAMP_INNER_DIA = 46.0         # Clamps 3.0 mm of glass perimeter over O-ring
OPTICAL_CLAMP_CHAMFER = 3.5            # 45 deg outward chamfer (opens to Ø 53.0 mm)
OPTICAL_CLAMP_SPIGOT_DIA = OPTICAL_POCKET_DIA - 0.4  # 52.1 mm sliding fit in pocket

# Upper Window: Thermal ZnSe/Germanium window (Ø 25.0 x 2.0 mm)
# Sealed with 18 x 2 mm ID O-ring (22 mm OD, matching "22 x 2 mm" spec nominal)
THERMAL_GLASS_DIA = 25.0
THERMAL_POCKET_DIA = THERMAL_GLASS_DIA + 2.0 * WINDOW_POCKET_RADIAL_CLEARANCE  # 25.5 mm
THERMAL_ORING_ID = 18.0
THERMAL_ORING_GROOVE_ID = 18.0
THERMAL_ORING_GROOVE_OD = THERMAL_ORING_GROOVE_ID + 2.0 * WINDOW_ORING_GROOVE_WIDTH  # 23.2 mm
THERMAL_THROUGH_BORE_DIA = 16.4        # 0.8 mm inner lip supporting O-ring; clears 56x42 FOV
THERMAL_BOLT_COUNT = 4
THERMAL_BOLT_CIRCLE_DIA = 36.0         # R = 18.0 mm -> bolts at X = +/-12.73 mm (45 deg)
THERMAL_BOLT_START_ANGLE = 45.0

# Thermal clamp ring
THERMAL_CLAMP_OD = 46.0                # R = 23.0 mm (5.0 mm margin past R = 18.0 bolts)
THERMAL_CLAMP_FLANGE_THICKNESS = 3.0   # Protrudes Y = [58.0, 61.0]
THERMAL_CLAMP_INNER_DIA = 20.6         # Clamps 2.2 mm of window perimeter over O-ring
THERMAL_CLAMP_CHAMFER = 4.2            # 45 deg flare starting 0.8 mm off glass (opens to Ø 29.0 mm)
THERMAL_CLAMP_SPIGOT_DIA = THERMAL_POCKET_DIA - 0.4  # 25.1 mm sliding fit in pocket

# M3 socket head screw counterbore in clamp rings (flush/recessed or flat washer face)
CLAMP_M3_HEAD_CLEARANCE_DIA = 6.0

# =============================================================================
# 5. Target Hardware Dimensions & Placement (Dummies & Internal Sled Reference)
# =============================================================================

# --- Tier 1: Compute & Power (Z = 0 .. 55 mm) ---
TIER1_Z_MIN = 0.0
TIER1_Z_MAX = 55.0

# Raspberry Pi 4 Model B (mounted inverted so SoC faces down to thermal block)
RPI_PCB_LENGTH = 85.0                  # Along X
RPI_PCB_WIDTH = 56.0                   # Along Y
RPI_PCB_THICKNESS = 1.6
RPI_MOUNT_PITCH_X = 58.0
RPI_MOUNT_PITCH_Y = 49.0
RPI_MOUNT_HOLE_DIA = 2.75              # M2.5
RPI_COMPONENT_HEIGHT = 15.6            # Tallest RJ45 / USB-A ports (facing -Z)
RPI_SOC_HEIGHT = 2.4                   # BCM2711 SoC height off PCB
RPI_CENTER_X = -4.0                    # Shifted -X to give 25 mm USB/RJ45 plug room on +X
RPI_CENTER_Y = -8.0                    # Y = [-36.0, +20.0], clear of PoE & vent
RPI_PCB_Z_BOTTOM = 18.0                # PCB spans Z = [18.0, 19.6]; RJ45 reaches Z = 2.4

# Passive aluminum thermal spacer block + thermal pad (SoC -> baseplate)
THERMAL_BLOCK_SIZE_X = 20.0
THERMAL_BLOCK_SIZE_Y = 20.0
THERMAL_PAD_THICKNESS = 0.6
THERMAL_BLOCK_HEIGHT = RPI_PCB_Z_BOTTOM - RPI_SOC_HEIGHT - THERMAL_PAD_THICKNESS  # 15.0 mm
# SoC approximate offset from Pi PCB center (toward microSD / -X side)
RPI_SOC_OFFSET_X = -13.5
RPI_SOC_OFFSET_Y = 4.0
THERMAL_BLOCK_CENTER_X = RPI_CENTER_X + RPI_SOC_OFFSET_X  # -17.5 mm
THERMAL_BLOCK_CENTER_Y = RPI_CENTER_Y + RPI_SOC_OFFSET_Y  # -4.0 mm

# Compact PoE Splitter (5 V / 3 A bare PCB, mounted above cable gland)
POE_LENGTH = 55.0                      # Along X
POE_WIDTH = 28.0                       # Along Y
POE_HEIGHT = 15.0                      # Along Z
POE_CENTER_X = 0.0
POE_CENTER_Y = 35.0                    # Y = [21.0, 49.0], 2.0 mm clear of flat inner wall
POE_Z_BOTTOM = 24.0                    # Z = [24.0, 39.0], clears M16 cable gland nut (Z <= 7)

# Silica gel desiccant bay reference (Tier 1 upper zone above Pi)
DESICCANT_SIZE = (40.0, 28.0, 14.0)
DESICCANT_CENTER = (-4.0, -8.0, 34.0)  # Above inverted Pi PCB (Z = 27.0 .. 41.0)

# --- Tier 2: Optical & Thermal Cameras (Z = 60 .. 180+ mm) ---
TIER2_Z_MIN = 60.0
TIER2_Z_MAX = 180.0

# Optical Camera: Arducam B0498 (IMX585) + LN043 Lens (8 mm, F1.6, C-Mount)
OPTICAL_PCB_SIZE = 34.0                # 34.0 x 34.0 mm
OPTICAL_PCB_THICKNESS = 1.6
OPTICAL_PCB_MOUNT_PITCH = 28.0         # Default 28.0 x 28.0 mm (M2)
OPTICAL_LENS_DIA = 39.0                # LN043 barrel OD
OPTICAL_LENS_LENGTH = 41.0             # LN043 barrel length
OPTICAL_TOTAL_DEPTH = 72.0             # Including PCB, C-mount adapter & 90 deg USB-C plug
OPTICAL_USB_REAR_DEPTH = 15.0          # Rear clearance allowance behind PCB for 90 deg USB-C
OPTICAL_MOUNT_ADAPTER_DEPTH = (
    OPTICAL_TOTAL_DEPTH
    - OPTICAL_LENS_LENGTH
    - OPTICAL_PCB_THICKNESS
    - OPTICAL_USB_REAR_DEPTH
)  # 14.4 mm C-mount flange / sensor housing between lens rear and PCB front

# Lens front sits 3.7 mm behind inner glass face (spec: 3.0 - 4.0 mm) and 0.7 mm behind inner wall
OPTICAL_LENS_FRONT_Y = FLAT_FRONT_Y_INNER - SLIDE_CLEARANCE  # 50.3 mm
OPTICAL_LENS_TO_GLASS_GAP = WINDOW_GLASS_SEAT_Y - OPTICAL_LENS_FRONT_Y  # 3.7 mm

# Thermal Camera: TOPDON TC001 (rotated 90 deg portrait orientation)
TC001_HEIGHT = 71.0                    # Vertical (Z) in portrait
TC001_WIDTH = 42.0                     # Horizontal (X) in portrait
TC001_DEPTH = 14.0                     # Along Y
TC001_LENS_DIA = 10.0                  # Front germanium lens bezel
TC001_LENS_PROTRUSION = 1.0            # Slight lens ring proud of body
TC001_FRONT_Y = FLAT_FRONT_Y_INNER - SLIDE_CLEARANCE  # 50.3 mm
TC001_USB_PLUG_SIZE = (14.0, 12.0, 10.0)  # 90 deg USB-C plug on side edge (+X)

# =============================================================================
# 6. Field-of-View (FOV) Cone Parameters
# =============================================================================
FOV_CONE_LENGTH = 140.0                # Visualization & clearance check length beyond front

# Optical FOV: 70 deg H x 43 deg V (from conservative front element aperture)
OPTICAL_FOV_H_DEG = 70.0
OPTICAL_FOV_V_DEG = 43.0
OPTICAL_PUPIL_DIA = 14.0               # Conservative LN043 front element diameter

# Thermal FOV: 56 deg H x 42 deg V (portrait-mounted TC001)
THERMAL_FOV_H_DEG = 56.0
THERMAL_FOV_V_DEG = 42.0
THERMAL_PUPIL_DIA = 8.0                # Conservative TC001 germanium lens diameter


def bolt_circle_positions(
    count: int,
    diameter: float,
    start_angle_deg: float = 0.0,
) -> list[tuple[float, float]]:
    """Return (x, y) coordinates for equally spaced bolts on a circle."""
    radius = diameter / 2.0
    step = 360.0 / count
    positions: list[tuple[float, float]] = []
    for i in range(count):
        angle_rad = math.radians(start_angle_deg + i * step)
        positions.append((radius * math.cos(angle_rad), radius * math.sin(angle_rad)))
    return positions
