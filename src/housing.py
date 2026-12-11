"""Part 2: 3D-printed white ASA outer housing.

Features:
    - Main cylinder OD 136.0 mm / ID 128.0 mm (4.0 mm nominal wall).
    - Flared bottom flange OD 150.0 mm x 10.0 mm with base O-ring face-seal
      groove and 6x M4 Ruthex brass heat-set insert blind bores.
    - Flattened elliptical top dome (total height 238.0 mm).
    - Planar vertical +Y front window face (inset 10.0 mm, ~71 mm wide,
      thickened to 7.0 mm) with 45 deg support-free internal & external ramps.
    - Curved integrated rain/sun visor (15.0 mm protrusion) angled at 45 deg
      for support-free printing and zero thermal FOV clipping.
    - Lower optical aperture (Ø 52 mm glass) and upper thermal aperture
      (Ø 25 mm ZnSe window), each with stepped pocket, O-ring groove, and
      4x M3 Ruthex heat-set insert blind bores.
"""

from __future__ import annotations

from build123d import (
    Align,
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Cylinder,
    EllipticalCenterArc,
    Line,
    Locations,
    Mode,
    Part,
    Plane,
    Polyline,
    extrude,
    make_face,
    revolve,
)

try:
    from src import params as p
except ImportError:
    import params as p


def _build_outer_solid() -> Part:
    """Build the solid outer envelope: flange + cylinder + elliptical dome."""
    r_flange = p.FLANGE_OD / 2.0
    r_outer = p.HOUSING_OD / 2.0
    z_flange = p.FLANGE_THICKNESS
    z_chamfer_top = z_flange + p.FLANGE_CHAMFER_HEIGHT
    z_cyl = p.HOUSING_CYLINDER_HEIGHT
    z_top = p.HOUSING_TOTAL_HEIGHT

    with BuildPart() as outer:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Line((0.0, 0.0), (r_flange, 0.0))
                Line((r_flange, 0.0), (r_flange, z_flange))
                Line((r_flange, z_flange), (r_outer, z_chamfer_top))
                Line((r_outer, z_chamfer_top), (r_outer, z_cyl))
                EllipticalCenterArc(
                    center=(0.0, z_cyl),
                    x_radius=r_outer,
                    y_radius=p.HOUSING_DOME_HEIGHT,
                    start_angle=0.0,
                    arc_size=90.0,
                )
                Line((0.0, z_top), (0.0, 0.0))
            make_face()
        revolve(axis=Axis.Z, revolution_arc=360.0)
    return outer.part


def _build_flat_front_cutter() -> Part:
    """Build the +Y planar window face cutter with 45 deg lower & upper ramps."""
    y_flat = p.FLAT_FRONT_Y_OUTER
    r_outer = p.HOUSING_OD / 2.0
    y_far = r_outer + 25.0

    # Lower 45 deg transition starts 1.0 mm above the bottom flange chamfer
    z_ramp_start = p.FLAT_FRONT_Z_START + 1.0  # 18.0 mm
    z_flat_bottom = z_ramp_start + (r_outer - y_flat)  # 28.0 mm

    # Upper 45 deg transition starts at VISOR_Z_BASE (181.0 mm)
    z_flat_top = p.VISOR_Z_BASE
    z_far_top = z_flat_top + (y_far - y_flat)

    # Plane.YZ has local X = global +Y, local Y = global +Z, normal = +X
    with BuildPart() as cutter:
        with BuildSketch(Plane.YZ):
            with BuildLine():
                Polyline(
                    (y_flat, z_flat_bottom),
                    (r_outer, z_ramp_start),
                    (y_far, z_ramp_start),
                    (y_far, z_far_top),
                    (y_flat, z_flat_top),
                    close=True,
                )
            make_face()
        extrude(amount=p.HOUSING_OD, both=True)
    return cutter.part


def _build_visor() -> Part:
    """Build the curved rain/sun visor above the upper thermal window.

    Profiled in YZ with a 45 deg upward underside (support-free printing, well
    above the 42 deg thermal FOV) and rainwater-shedding top slope, trimmed
    radially to a concentric cylinder of radius (FLAT_FRONT_Y_OUTER + VISOR_PROTRUSION).
    """
    y_flat = p.FLAT_FRONT_Y_OUTER
    y_tip = y_flat + p.VISOR_PROTRUSION  # 73.0 mm
    z_base = p.VISOR_Z_BASE              # 181.0 mm
    z_tip_bot = z_base + p.VISOR_PROTRUSION  # 196.0 mm (45 deg underside)
    z_tip_top = z_tip_bot + p.VISOR_TIP_THICKNESS  # 200.0 mm

    # Anchor back inside outer wall (will be cleanly trimmed by inner cavity subtraction)
    y_anchor = p.FLAT_FRONT_Y_INNER + 1.0  # 52.0 mm
    z_anchor_top = z_tip_top + 6.0         # 206.0 mm (sheds water forward)

    # Extrude visor profile across flat front chord width
    half_width = p.VISOR_WIDTH / 2.0

    with BuildPart() as visor_raw:
        with BuildSketch(Plane.YZ):
            with BuildLine():
                Polyline(
                    (y_anchor, z_base),
                    (y_flat, z_base),
                    (y_tip, z_tip_bot),
                    (y_tip, z_tip_top),
                    (y_anchor, z_anchor_top),
                    close=True,
                )
            make_face()
        extrude(amount=half_width, both=True)

        # Trim outer contour to a concentric cylinder so the visor wraps smoothly
        Cylinder(
            radius=y_tip,
            height=p.HOUSING_TOTAL_HEIGHT,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.INTERSECT,
        )

    return visor_raw.part


def _build_inner_cavity() -> Part:
    """Build the internal cavity solid (uniform 4 mm walls + 7 mm flat front)."""
    r_inner = p.HOUSING_ID / 2.0
    r_flange_in = p.FLANGE_INNER_ID / 2.0
    z_lip = p.FLANGE_INNER_LIP_HEIGHT
    z_lip_top = z_lip + p.FLANGE_INNER_CHAMFER
    z_cyl = p.HOUSING_CYLINDER_HEIGHT
    dome_inner_h = p.HOUSING_DOME_HEIGHT - p.HOUSING_WALL
    z_top_in = z_cyl + dome_inner_h

    # Revolved circular inner cavity extending 1 mm below Z = 0 for clean bottom cut
    with BuildPart() as cavity:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Line((0.0, -1.0), (r_flange_in, -1.0))
                Line((r_flange_in, -1.0), (r_flange_in, z_lip))
                Line((r_flange_in, z_lip), (r_inner, z_lip_top))
                Line((r_inner, z_lip_top), (r_inner, z_cyl))
                EllipticalCenterArc(
                    center=(0.0, z_cyl),
                    x_radius=r_inner,
                    y_radius=dome_inner_h,
                    start_angle=0.0,
                    arc_size=90.0,
                )
                Line((0.0, z_top_in), (0.0, -1.0))
            make_face()
        revolve(axis=Axis.Z, revolution_arc=360.0)

        # Keep the flat front inner wall at Y = FLAT_FRONT_Y_INNER (51.0 mm)
        # with a 45 deg internal transition from Z = 17.0 (Y = 64.0) to Z = 30.0 (Y = 51.0)
        y_in = p.FLAT_FRONT_Y_INNER
        z_ramp_start = p.FLAT_FRONT_Z_START
        z_ramp_end = z_ramp_start + (r_inner - y_in)  # 30.0 mm (exact 45 deg)
        y_far = r_inner + 10.0

        with BuildSketch(Plane.YZ):
            with BuildLine():
                Polyline(
                    (y_in, z_ramp_end),
                    (r_inner, z_ramp_start),
                    (y_far, z_ramp_start),
                    (y_far, p.HOUSING_TOTAL_HEIGHT),
                    (y_in, p.HOUSING_TOTAL_HEIGHT),
                    close=True,
                )
            make_face()
        extrude(amount=p.HOUSING_OD, both=True, mode=Mode.SUBTRACT)

    return cavity.part


def _subtract_window_aperture(
    axis_z: float,
    through_dia: float,
    pocket_dia: float,
    oring_groove_id: float,
    oring_groove_od: float,
    bolt_count: int,
    bolt_bcd: float,
    bolt_start_angle: float,
) -> Part:
    """Build the subtraction tool for one front window aperture + O-ring + 4x M3 inserts."""
    window_plane = Plane(
        origin=(0.0, p.FLAT_FRONT_Y_OUTER, axis_z),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )
    bolt_pts = p.bolt_circle_positions(bolt_count, bolt_bcd, bolt_start_angle)
    overcut = 1.0

    with BuildPart() as tool:
        with Locations(window_plane):
            # 1. Through-aperture bore completely piercing the 7 mm flat front wall
            Cylinder(
                radius=through_dia / 2.0,
                height=p.FLAT_FRONT_WALL + 4.0,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
            )
            # Extend slightly outward to avoid coplanar face on Y = FLAT_FRONT_Y_OUTER
            with Locations([(0.0, 0.0, overcut)]):
                # 2. Stepped glass & clamp-spigot pocket (depth = WINDOW_POCKET_DEPTH)
                Cylinder(
                    radius=pocket_dia / 2.0,
                    height=p.WINDOW_POCKET_DEPTH + overcut,
                    align=(Align.CENTER, Align.CENTER, Align.MAX),
                )

            # 4. 4x M3 Ruthex brass heat-set insert blind bores
            with Locations([(x, y, overcut) for x, y in bolt_pts]):
                Cylinder(
                    radius=p.INSERT_M3_BORE_DIA / 2.0,
                    height=p.INSERT_M3_BORE_DEPTH + overcut,
                    align=(Align.CENTER, Align.CENTER, Align.MAX),
                )

        # 3. Annular O-ring face-seal groove below the glass seat (global plane)
        groove_plane = window_plane.offset(-p.WINDOW_POCKET_DEPTH + 0.1)
        with BuildSketch(groove_plane):
            Circle(radius=oring_groove_od / 2.0)
            Circle(radius=oring_groove_id / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=-(p.WINDOW_ORING_GROOVE_DEPTH + 0.1))

    return tool.part


def build_housing() -> Part:
    """Build the complete 3D-printed ASA outer housing."""
    outer = _build_outer_solid()
    flat_cut = _build_flat_front_cutter()
    visor = _build_visor()
    cavity = _build_inner_cavity()

    # Combine solid outer shell, flat front, visor, then hollow out interior
    shell = (outer - flat_cut + visor) - cavity

    # Cut base O-ring face-seal groove and 6x M4 insert bores in bottom face (Z = 0)
    flange_bolt_pts = p.bolt_circle_positions(
        p.FLANGE_BOLT_COUNT,
        p.FLANGE_BOLT_CIRCLE_DIA,
        p.FLANGE_BOLT_START_ANGLE,
    )
    overcut = 0.5
    with BuildPart() as base_cuts:
        # Base O-ring annular groove (Z = [0, BASE_ORING_GROOVE_DEPTH])
        with BuildSketch(Plane.XY.offset(-overcut)):
            Circle(radius=p.BASE_ORING_GROOVE_OD / 2.0)
            Circle(radius=p.BASE_ORING_GROOVE_ID / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=p.BASE_ORING_GROOVE_DEPTH + overcut)

        # 6x M4 Ruthex heat-set insert blind bores (Z = [0, INSERT_M4_BORE_DEPTH])
        with Locations([(x, y, -overcut) for x, y in flange_bolt_pts]):
            Cylinder(
                radius=p.INSERT_M4_BORE_DIA / 2.0,
                height=p.INSERT_M4_BORE_DEPTH + overcut,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

    shell = shell - base_cuts.part

    # Cut lower optical aperture (Ø 52 mm glass)
    optical_cut = _subtract_window_aperture(
        axis_z=p.OPTICAL_AXIS_Z,
        through_dia=p.OPTICAL_THROUGH_BORE_DIA,
        pocket_dia=p.OPTICAL_POCKET_DIA,
        oring_groove_id=p.OPTICAL_ORING_GROOVE_ID,
        oring_groove_od=p.OPTICAL_ORING_GROOVE_OD,
        bolt_count=p.OPTICAL_BOLT_COUNT,
        bolt_bcd=p.OPTICAL_BOLT_CIRCLE_DIA,
        bolt_start_angle=p.OPTICAL_BOLT_START_ANGLE,
    )

    # Cut upper thermal aperture (Ø 25 mm ZnSe window)
    thermal_cut = _subtract_window_aperture(
        axis_z=p.THERMAL_AXIS_Z,
        through_dia=p.THERMAL_THROUGH_BORE_DIA,
        pocket_dia=p.THERMAL_POCKET_DIA,
        oring_groove_id=p.THERMAL_ORING_GROOVE_ID,
        oring_groove_od=p.THERMAL_ORING_GROOVE_OD,
        bolt_count=p.THERMAL_BOLT_COUNT,
        bolt_bcd=p.THERMAL_BOLT_CIRCLE_DIA,
        bolt_start_angle=p.THERMAL_BOLT_START_ANGLE,
    )

    housing = shell - optical_cut - thermal_cut

    # Ensure we return a clean Part wrapper
    if not isinstance(housing, Part):
        housing = Part(housing.wrapped)

    housing.label = "Outer Housing (ASA)"
    housing.color = Color(0.95, 0.96, 0.98)
    return housing


if __name__ == "__main__":
    import socket

    housing = build_housing()
    solids = housing.solids()
    bb = housing.bounding_box()
    print(
        f"Housing valid: {housing.is_valid}, solids: {len(solids)}, "
        f"volume: {housing.volume:.1f} mm^3"
    )
    print(
        f"Bounding box: X=[{bb.min.X:.1f}, {bb.max.X:.1f}], "
        f"Y=[{bb.min.Y:.1f}, {bb.max.Y:.1f}], Z=[{bb.min.Z:.1f}, {bb.max.Z:.1f}]"
    )
    try:
        with socket.create_connection(("127.0.0.1", 3939), timeout=0.15):
            viewer_ready = True
    except OSError:
        viewer_ready = False
    if viewer_ready:
        from ocp_vscode import show

        show(housing)
