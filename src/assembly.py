"""Full masthead camera enclosure assembly, hardware dummies, FOV cones & checks.

Run directly to verify B-Rep validity, rigid-body clearances, and zero FOV
obstruction, and to push an interactive preview (with translucent ASA housing)
to `ocp_vscode` when a viewer is active.
"""

from __future__ import annotations

import math
import socket
import sys
from dataclasses import dataclass

from build123d import (
    Align,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    Cylinder,
    Location,
    Locations,
    Mode,
    Part,
    Plane,
    Rectangle,
    extrude,
    loft,
)

try:
    from src import params as p
    from src.baseplate import build_baseplate
    from src.clamp_rings import build_optical_clamp_ring, build_thermal_clamp_ring
    from src.housing import build_housing
except ImportError:
    import params as p
    from baseplate import build_baseplate
    from clamp_rings import build_optical_clamp_ring, build_thermal_clamp_ring
    from housing import build_housing


# =============================================================================
# Glazing & Elastomer Seal Models
# =============================================================================
def _build_window_disc(
    diameter: float,
    thickness: float,
    axis_z: float,
    label: str,
    color: Color,
) -> Part:
    """Build a flat circular protective window seated at Y = WINDOW_GLASS_SEAT_Y."""
    plane = Plane(
        origin=(0.0, p.WINDOW_GLASS_SEAT_Y, axis_z),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )
    with BuildPart() as bp:
        with Locations(plane):
            Cylinder(
                radius=diameter / 2.0,
                height=thickness,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
    part = bp.part
    part.label = label
    part.color = color
    return part


def _build_seated_oring_xy(
    groove_id: float,
    groove_od: float,
    groove_depth: float,
    label: str,
) -> Part:
    """Build a seated (compressed) base O-ring fitting cleanly inside its groove."""
    margin = 0.08
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(margin)):
            Circle(radius=groove_od / 2.0 - margin)
            Circle(radius=groove_id / 2.0 + margin, mode=Mode.SUBTRACT)
        extrude(amount=groove_depth - 2.0 * margin)
    part = bp.part
    part.label = label
    part.color = Color(0.12, 0.12, 0.14)
    return part


def _build_seated_window_oring(
    groove_id: float,
    groove_od: float,
    axis_z: float,
    label: str,
) -> Part:
    """Build a seated (compressed) window face-seal O-ring inside its groove."""
    margin = 0.08
    plane = Plane(
        origin=(0.0, p.WINDOW_GLASS_SEAT_Y - margin, axis_z),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )
    with BuildPart() as bp:
        with BuildSketch(plane):
            Circle(radius=groove_od / 2.0 - margin)
            Circle(radius=groove_id / 2.0 + margin, mode=Mode.SUBTRACT)
        extrude(amount=-(p.WINDOW_ORING_GROOVE_DEPTH - 2.0 * margin))
    part = bp.part
    part.label = label
    part.color = Color(0.12, 0.12, 0.14)
    return part


# =============================================================================
# Hardware Dummy Models (Envelope & Clearance Verification)
# =============================================================================
def build_rpi4_dummy() -> Part:
    """Build an inverted Raspberry Pi 4 Model B dummy (SoC & ports facing -Z)."""
    cx = p.RPI_CENTER_X
    cy = p.RPI_CENTER_Y
    z_pcb = p.RPI_PCB_Z_BOTTOM

    with BuildPart() as bp:
        # Main PCB (85 x 56 x 1.6 mm)
        with Locations([(cx, cy, z_pcb)]):
            Box(
                p.RPI_PCB_LENGTH,
                p.RPI_PCB_WIDTH,
                p.RPI_PCB_THICKNESS,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

        # BCM2711 SoC package facing -Z (2.4 mm tall)
        with Locations([(p.THERMAL_BLOCK_CENTER_X, p.THERMAL_BLOCK_CENTER_Y, z_pcb)]):
            Box(
                15.0,
                15.0,
                p.RPI_SOC_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )

        # RJ45 + 2x stacked USB-A ports along +X edge facing -Z (15.6 mm tall)
        port_depth = 21.0
        port_x = cx + p.RPI_PCB_LENGTH / 2.0 - port_depth / 2.0
        with Locations([(port_x, cy, z_pcb)]):
            Box(
                port_depth,
                50.0,
                p.RPI_COMPONENT_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )

        # 40-pin GPIO header strip along +Y edge facing -Z (8.5 mm tall)
        with Locations([(cx - 10.0, cy + p.RPI_PCB_WIDTH / 2.0 - 3.5, z_pcb)]):
            Box(
                51.0,
                5.0,
                8.5,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )

    part = bp.part
    part.label = "Dummy: Raspberry Pi 4 B"
    part.color = Color(0.14, 0.55, 0.24)
    return part


def build_thermal_block_dummy() -> Part:
    """Build the passive aluminum thermal spacer block + thermal pad on baseplate."""
    with BuildPart() as bp:
        with Locations([(p.THERMAL_BLOCK_CENTER_X, p.THERMAL_BLOCK_CENTER_Y, 0.0)]):
            Box(
                p.THERMAL_BLOCK_SIZE_X,
                p.THERMAL_BLOCK_SIZE_Y,
                p.THERMAL_BLOCK_HEIGHT + p.THERMAL_PAD_THICKNESS,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
    part = bp.part
    part.label = "Dummy: SoC Thermal Block + Pad"
    part.color = Color(0.30, 0.62, 0.88)
    return part


def build_poe_splitter_dummy() -> Part:
    """Build the decased 5 V / 3 A PoE splitter PCB envelope dummy."""
    with BuildPart() as bp:
        with Locations([(p.POE_CENTER_X, p.POE_CENTER_Y, p.POE_Z_BOTTOM)]):
            Box(
                p.POE_LENGTH,
                p.POE_WIDTH,
                p.POE_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
    part = bp.part
    part.label = "Dummy: PoE Splitter (5V/3A)"
    part.color = Color(0.15, 0.32, 0.65)
    return part


def build_desiccant_dummy() -> Part:
    """Build a placeholder silica gel desiccant pack envelope on Tier 1."""
    sx, sy, sz = p.DESICCANT_SIZE
    cx, cy, cz = p.DESICCANT_CENTER
    with BuildPart() as bp:
        with Locations([(cx, cy, cz)]):
            Box(sx, sy, sz, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    part = bp.part
    part.label = "Dummy: Silica Gel Pack"
    part.color = Color(0.88, 0.85, 0.72)
    return part


def build_baseplate_fittings_dummy() -> Part:
    """Build M16 cable gland and M12 ePTFE vent envelope dummies (clears plate holes)."""
    z_bot = -p.BASEPLATE_THICKNESS
    with BuildPart() as bp:
        # M16 IP68 cable gland (underside body + internal locknut + thread)
        gx, gy = p.CABLE_GLAND_POS
        with Locations([(gx, gy, 0.0)]):
            Cylinder(
                radius=p.CABLE_GLAND_NUT_OD / 2.0,
                height=p.CABLE_GLAND_NUT_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
        with Locations([(gx, gy, z_bot)]):
            Cylinder(
                radius=p.CABLE_GLAND_NUT_OD / 2.0,
                height=24.0,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )
        # Threaded shank inside plate bore (clearance fit)
        with Locations([(gx, gy, z_bot)]):
            Cylinder(
                radius=(p.CABLE_GLAND_HOLE_DIA - 0.5) / 2.0,
                height=p.BASEPLATE_THICKNESS,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

        # M12 IP68 ePTFE vent (underside cap + internal locknut + thread)
        vx, vy = p.VENT_POS
        with Locations([(vx, vy, 0.0)]):
            Cylinder(
                radius=p.VENT_NUT_OD / 2.0,
                height=p.VENT_NUT_HEIGHT,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
        with Locations([(vx, vy, z_bot)]):
            Cylinder(
                radius=p.VENT_NUT_OD / 2.0,
                height=10.0,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )
        with Locations([(vx, vy, z_bot)]):
            Cylinder(
                radius=(p.VENT_HOLE_DIA - 0.4) / 2.0,
                height=p.BASEPLATE_THICKNESS,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

    part = bp.part
    part.label = "Dummy: M16 Gland & M12 Vent"
    part.color = Color(0.22, 0.24, 0.28)
    return part


def build_optical_camera_dummy() -> Part:
    """Build Arducam B0498 (IMX585) + LN043 (Ø 39 x 41 mm) + 90 deg USB-C dummy."""
    y_front = p.OPTICAL_LENS_FRONT_Y
    z_axis = p.OPTICAL_AXIS_Z

    y_lens_back = y_front - p.OPTICAL_LENS_LENGTH
    y_pcb_front = y_lens_back - p.OPTICAL_MOUNT_ADAPTER_DEPTH
    y_pcb_back = y_pcb_front - p.OPTICAL_PCB_THICKNESS

    front_plane = Plane(
        origin=(0.0, y_front, z_axis),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )

    with BuildPart() as bp:
        # 1. LN043 C-mount lens barrel (Ø 39.0 x 41.0 mm)
        with Locations(front_plane):
            Cylinder(
                radius=p.OPTICAL_LENS_DIA / 2.0,
                height=p.OPTICAL_LENS_LENGTH,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )

        # 2. C-mount adapter / sensor housing between lens rear and PCB front
        adapter_plane = Plane(
            origin=(0.0, y_lens_back, z_axis),
            x_dir=(1.0, 0.0, 0.0),
            z_dir=(0.0, 1.0, 0.0),
        )
        with Locations(adapter_plane):
            Cylinder(
                radius=15.0,
                height=p.OPTICAL_MOUNT_ADAPTER_DEPTH,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )

        # 3. Arducam B0498 sensor PCB (34.0 x 34.0 x 1.6 mm)
        with Locations([(0.0, y_pcb_front, z_axis)]):
            Box(
                p.OPTICAL_PCB_SIZE,
                p.OPTICAL_PCB_THICKNESS,
                p.OPTICAL_PCB_SIZE,
                align=(Align.CENTER, Align.MAX, Align.CENTER),
            )

        # 4. Rear 90 deg USB-C plug & bend clearance envelope (15.0 mm behind PCB)
        with Locations([(0.0, y_pcb_back, z_axis)]):
            Box(
                18.0,
                p.OPTICAL_USB_REAR_DEPTH,
                16.0,
                align=(Align.CENTER, Align.MAX, Align.CENTER),
            )

    part = bp.part
    part.label = "Dummy: Arducam B0498 + LN043"
    part.color = Color(0.18, 0.20, 0.25)
    return part


def build_thermal_camera_dummy() -> Part:
    """Build TOPDON TC001 dummy rotated 90 deg (portrait: 42 W x 14 D x 71 H mm)."""
    y_lens_front = p.TC001_FRONT_Y
    y_body_front = y_lens_front - p.TC001_LENS_PROTRUSION
    z_axis = p.THERMAL_AXIS_Z

    lens_plane = Plane(
        origin=(0.0, y_lens_front, z_axis),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )

    with BuildPart() as bp:
        # 1. Portrait camera body (42 W x 14 D x 71 H mm)
        with Locations([(0.0, y_body_front, z_axis)]):
            Box(
                p.TC001_WIDTH,
                p.TC001_DEPTH,
                p.TC001_HEIGHT,
                align=(Align.CENTER, Align.MAX, Align.CENTER),
            )

        # 2. Front germanium lens bezel
        with Locations(lens_plane):
            Cylinder(
                radius=p.TC001_LENS_DIA / 2.0,
                height=p.TC001_LENS_PROTRUSION,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )

        # 3. 90 deg USB-C extension plug exiting the +X side edge of portrait body
        ux, uy, uz = p.TC001_USB_PLUG_SIZE
        with Locations(
            [(p.TC001_WIDTH / 2.0, y_body_front - p.TC001_DEPTH / 2.0, z_axis)]
        ):
            Box(
                ux,
                uy,
                uz,
                align=(Align.MIN, Align.CENTER, Align.CENTER),
            )

    part = bp.part
    part.label = "Dummy: TOPDON TC001 (Portrait)"
    part.color = Color(0.72, 0.26, 0.16)
    return part


# =============================================================================
# Field-of-View (FOV) Frustum Cones
# =============================================================================
def build_fov_cone(
    start_y: float,
    axis_z: float,
    pupil_dia: float,
    fov_h_deg: float,
    fov_v_deg: float,
    length: float,
    label: str,
    color: Color,
) -> Part:
    """Build a rectangular FOV frustum extending along +Y from the lens pupil.

    Using the full lens pupil square (`pupil_dia x pupil_dia`) as the near
    cross-section is conservative: if this frustum clears every opaque part,
    all marginal rays from the entire entrance pupil are guaranteed unclipped.
    """
    far_w = pupil_dia + 2.0 * length * math.tan(math.radians(fov_h_deg / 2.0))
    far_h = pupil_dia + 2.0 * length * math.tan(math.radians(fov_v_deg / 2.0))

    near_plane = Plane(
        origin=(0.0, start_y, axis_z),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )
    far_plane = Plane(
        origin=(0.0, start_y + length, axis_z),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )

    with BuildPart() as bp:
        with BuildSketch(near_plane):
            Rectangle(pupil_dia, pupil_dia)
        with BuildSketch(far_plane):
            Rectangle(far_w, far_h)
        loft()

    part = bp.part
    part.label = label
    part.color = color
    return part


# =============================================================================
# Assembly & Automated Verification
# =============================================================================
@dataclass
class EnclosureAssembly:
    """Container holding all manufactured parts, glazing, dummies, and FOV cones."""

    baseplate: Part
    housing: Part
    optical_clamp: Part
    thermal_clamp: Part
    optical_glass: Part
    thermal_window: Part
    base_oring: Part
    optical_oring: Part
    thermal_oring: Part
    rpi4: Part
    thermal_block: Part
    poe_splitter: Part
    desiccant: Part
    fittings: Part
    optical_camera: Part
    thermal_camera: Part
    optical_fov: Part
    thermal_fov: Part

    def rigid_parts(self) -> list[Part]:
        """All physical parts & dummies that must never overlap each other."""
        return [
            self.baseplate,
            self.housing,
            self.optical_clamp,
            self.thermal_clamp,
            self.optical_glass,
            self.thermal_window,
            self.base_oring,
            self.optical_oring,
            self.thermal_oring,
            self.rpi4,
            self.thermal_block,
            self.poe_splitter,
            self.desiccant,
            self.fittings,
            self.optical_camera,
            self.thermal_camera,
        ]

    def opaque_enclosure_parts(self) -> list[Part]:
        """Opaque enclosure parts that must never clip either FOV cone."""
        return [
            self.baseplate,
            self.housing,
            self.optical_clamp,
            self.thermal_clamp,
        ]


def build_assembly() -> EnclosureAssembly:
    """Construct all parts, dummies, seals, and FOV cones in global coordinates."""
    baseplate = build_baseplate()
    housing = build_housing()
    # Translucent white ASA for live inspection of internal hardware clearances
    housing.color = Color(0.95, 0.96, 0.98, 0.35)

    optical_clamp = build_optical_clamp_ring(positioned=True)
    thermal_clamp = build_thermal_clamp_ring(positioned=True)

    optical_glass = _build_window_disc(
        diameter=p.OPTICAL_GLASS_DIA,
        thickness=p.WINDOW_GLASS_THICKNESS,
        axis_z=p.OPTICAL_AXIS_Z,
        label="Optical AR Glass (Ø52x2)",
        color=Color(0.55, 0.80, 0.95, 0.45),
    )
    thermal_window = _build_window_disc(
        diameter=p.THERMAL_GLASS_DIA,
        thickness=p.WINDOW_GLASS_THICKNESS,
        axis_z=p.THERMAL_AXIS_Z,
        label="Thermal ZnSe Window (Ø25x2)",
        color=Color(0.95, 0.72, 0.18, 0.60),
    )

    base_oring = _build_seated_oring_xy(
        groove_id=p.BASE_ORING_GROOVE_ID,
        groove_od=p.BASE_ORING_GROOVE_OD,
        groove_depth=p.BASE_ORING_GROOVE_DEPTH,
        label="O-Ring: Base (128x2.5)",
    )
    optical_oring = _build_seated_window_oring(
        groove_id=p.OPTICAL_ORING_GROOVE_ID,
        groove_od=p.OPTICAL_ORING_GROOVE_OD,
        axis_z=p.OPTICAL_AXIS_Z,
        label="O-Ring: Optical (44x2 / OD48)",
    )
    thermal_oring = _build_seated_window_oring(
        groove_id=p.THERMAL_ORING_GROOVE_ID,
        groove_od=p.THERMAL_ORING_GROOVE_OD,
        axis_z=p.THERMAL_AXIS_Z,
        label="O-Ring: Thermal (18x2 / OD22)",
    )

    rpi4 = build_rpi4_dummy()
    thermal_block = build_thermal_block_dummy()
    poe_splitter = build_poe_splitter_dummy()
    desiccant = build_desiccant_dummy()
    fittings = build_baseplate_fittings_dummy()
    optical_camera = build_optical_camera_dummy()
    thermal_camera = build_thermal_camera_dummy()

    # Start FOV cones 0.05 mm ahead of the camera front face for clean boolean checks
    optical_fov = build_fov_cone(
        start_y=p.OPTICAL_LENS_FRONT_Y + 0.05,
        axis_z=p.OPTICAL_AXIS_Z,
        pupil_dia=p.OPTICAL_PUPIL_DIA,
        fov_h_deg=p.OPTICAL_FOV_H_DEG,
        fov_v_deg=p.OPTICAL_FOV_V_DEG,
        length=p.FOV_CONE_LENGTH,
        label="FOV: Optical (70x43 deg)",
        color=Color(0.05, 0.85, 0.95, 0.18),
    )
    thermal_fov = build_fov_cone(
        start_y=p.TC001_FRONT_Y + 0.05,
        axis_z=p.THERMAL_AXIS_Z,
        pupil_dia=p.THERMAL_PUPIL_DIA,
        fov_h_deg=p.THERMAL_FOV_H_DEG,
        fov_v_deg=p.THERMAL_FOV_V_DEG,
        length=p.FOV_CONE_LENGTH,
        label="FOV: Thermal (56x42 deg)",
        color=Color(1.00, 0.42, 0.05, 0.22),
    )

    return EnclosureAssembly(
        baseplate=baseplate,
        housing=housing,
        optical_clamp=optical_clamp,
        thermal_clamp=thermal_clamp,
        optical_glass=optical_glass,
        thermal_window=thermal_window,
        base_oring=base_oring,
        optical_oring=optical_oring,
        thermal_oring=thermal_oring,
        rpi4=rpi4,
        thermal_block=thermal_block,
        poe_splitter=poe_splitter,
        desiccant=desiccant,
        fittings=fittings,
        optical_camera=optical_camera,
        thermal_camera=thermal_camera,
        optical_fov=optical_fov,
        thermal_fov=thermal_fov,
    )


def _intersection_volume(a: Part, b: Part) -> float:
    """Compute exact B-Rep intersection volume (mm^3), using AABB fast-reject."""
    ba = a.bounding_box()
    bb = b.bounding_box()
    eps = 1e-4
    if (
        ba.max.X <= bb.min.X + eps
        or bb.max.X <= ba.min.X + eps
        or ba.max.Y <= bb.min.Y + eps
        or bb.max.Y <= ba.min.Y + eps
        or ba.max.Z <= bb.min.Z + eps
        or bb.max.Z <= ba.min.Z + eps
    ):
        return 0.0

    common = a & b
    if common is None:
        return 0.0
    solids = common.solids()
    if not solids:
        return 0.0
    return sum(s.volume for s in solids)


def verify_assembly(asm: EnclosureAssembly, tol_mm3: float = 1e-3) -> bool:
    """Run B-Rep validity, pairwise interference, and FOV obstruction checks."""
    all_ok = True
    parts = asm.rigid_parts()

    print("=== 1. B-Rep Validity Check ===")
    for part in [*parts, asm.optical_fov, asm.thermal_fov]:
        valid = part.is_valid
        n_solids = len(part.solids())
        status = "OK" if valid and n_solids >= 1 else "FAIL"
        if status != "OK":
            all_ok = False
        print(
            f"  [{status}] {part.label:<34s} valid={valid} solids={n_solids} "
            f"vol={part.volume:9.1f} mm^3"
        )

    print("\n=== 2. Pairwise Rigid-Body Interference Check ===")
    collisions: list[tuple[str, str, float]] = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            vol = _intersection_volume(parts[i], parts[j])
            if vol > tol_mm3:
                collisions.append((parts[i].label, parts[j].label, vol))
    if collisions:
        all_ok = False
        for name_a, name_b, vol in collisions:
            print(f"  [COLLISION] {name_a} <-> {name_b}: {vol:.3f} mm^3")
    else:
        n_pairs = len(parts) * (len(parts) - 1) // 2
        print(f"  [OK] Zero collisions across all {n_pairs} part pairs (tol {tol_mm3} mm^3).")

    print("\n=== 3. Field-of-View (FOV) Obstruction Check ===")
    fov_checks = [
        (asm.optical_fov, asm.opaque_enclosure_parts()),
        (asm.thermal_fov, asm.opaque_enclosure_parts()),
    ]
    for fov_cone, obstacles in fov_checks:
        blocked = False
        for obs in obstacles:
            vol = _intersection_volume(fov_cone, obs)
            if vol > tol_mm3:
                all_ok = False
                blocked = True
                print(f"  [BLOCKED] {fov_cone.label} clipped by {obs.label}: {vol:.3f} mm^3")
        if not blocked:
            print(f"  [OK] {fov_cone.label} completely unobstructed.")

    print("\n=== 4. Vertical Slip-Over Assembly Check ===")
    internals = [
        asm.rpi4,
        asm.thermal_block,
        asm.poe_splitter,
        asm.desiccant,
        asm.fittings,
        asm.optical_camera,
        asm.thermal_camera,
    ]
    slip_hits: list[tuple[float, str, float]] = []
    for dz in (10.0, 30.0, 60.0, 100.0, 140.0, 180.0):
        lifted_housing = asm.housing.moved(Location((0.0, 0.0, dz)))
        for item in internals:
            vol = _intersection_volume(lifted_housing, item)
            if vol > tol_mm3:
                slip_hits.append((dz, item.label, vol))
    if slip_hits:
        all_ok = False
        for dz, name, vol in slip_hits:
            print(f"  [COLLISION] Housing at dz=+{dz:.0f} mm <-> {name}: {vol:.3f} mm^3")
    else:
        print("  [OK] Outer housing slides cleanly over all internal hardware (dz = +10..+180 mm).")

    print("\n=== 5. Key Engineering Clearances ===")
    visor_tip_y = p.FLAT_FRONT_Y_OUTER + p.VISOR_PROTRUSION
    visor_tip_z = p.VISOR_Z_BASE + p.VISOR_PROTRUSION
    thermal_fov_top_at_visor = (
        p.THERMAL_AXIS_Z
        + p.THERMAL_PUPIL_DIA / 2.0
        + (visor_tip_y - p.TC001_FRONT_Y)
        * math.tan(math.radians(p.THERMAL_FOV_V_DEG / 2.0))
    )
    print(f"  Total enclosure height:          {p.HOUSING_TOTAL_HEIGHT:.1f} mm (+ {p.BASEPLATE_THICKNESS:.1f} mm plate)")
    print(f"  Optical <-> Thermal axis pitch:  {p.CAMERA_VERTICAL_SPACING:.1f} mm (spec: 72.0-75.0 mm)")
    print(f"  LN043 lens-to-glass gap:         {p.OPTICAL_LENS_TO_GLASS_GAP:.2f} mm (spec: 3.0-4.0 mm)")
    print(f"  Camera-to-inner-wall clearance:  {p.SLIDE_CLEARANCE:.2f} mm (vertical slip-over)")
    print(
        f"  Visor lip clearance over thermal FOV (at Y={visor_tip_y:.1f}): "
        f"{visor_tip_z - thermal_fov_top_at_visor:.2f} mm"
    )
    print(f"  Overall status: {'PASS' if all_ok else 'FAIL'}")
    return all_ok


def _ocp_viewer_reachable(host: str = "127.0.0.1", port: int = 3939) -> bool:
    """Return True if an ocp_vscode viewer websocket server is listening."""
    try:
        with socket.create_connection((host, port), timeout=0.15):
            return True
    except OSError:
        return False


def show_assembly(asm: EnclosureAssembly) -> None:
    """Push the full assembly with translucent housing & FOV cones to ocp_vscode."""
    from ocp_vscode import show

    enclosure_group = Compound(
        label="Enclosure",
        children=[
            asm.baseplate,
            asm.housing,
            asm.optical_clamp,
            asm.thermal_clamp,
        ],
    )
    glazing_group = Compound(
        label="Glazing & O-Rings",
        children=[
            asm.optical_glass,
            asm.thermal_window,
            asm.base_oring,
            asm.optical_oring,
            asm.thermal_oring,
        ],
    )
    hardware_group = Compound(
        label="Hardware Dummies",
        children=[
            asm.rpi4,
            asm.thermal_block,
            asm.poe_splitter,
            asm.desiccant,
            asm.fittings,
            asm.optical_camera,
            asm.thermal_camera,
        ],
    )
    fov_group = Compound(
        label="FOV Cones",
        children=[
            asm.optical_fov,
            asm.thermal_fov,
        ],
    )

    show(
        enclosure_group,
        glazing_group,
        hardware_group,
        fov_group,
        names=["Enclosure", "Glazing & O-Rings", "Hardware Dummies", "FOV Cones"],
        reset_camera=True,
    )


if __name__ == "__main__":
    assembly = build_assembly()
    ok = verify_assembly(assembly)

    if "--check-only" not in sys.argv:
        if _ocp_viewer_reachable():
            show_assembly(assembly)
        else:
            print(
                "\n[INFO] ocp_vscode viewer not detected on 127.0.0.1:3939; "
                "open the OCP CAD Viewer panel in VS Code and re-run to inspect in 3D."
            )

    sys.exit(0 if ok else 1)
