"""Part 3: 3D-printed ASA window clamp rings (optical & thermal bezels).

Each clamp ring:
    - Attaches to the housing's flat front face via 4x M3 screws into Ruthex
      brass heat-set inserts.
    - Includes a centering rear spigot that enters the window pocket and presses
      evenly onto the glass/ZnSe outer perimeter over the O-ring.
    - Features a 45 deg outward-chamfered inner opening to prevent FOV clipping.

Local part frame (when positioned=False):
    - Z = 0.0 sits flush against the housing flat front face.
    - Z = -WINDOW_CLAMP_SPIGOT_DEPTH touches the outer surface of the glass.
    - Z = +flange_thickness is the front outer face of the bezel.
"""

from __future__ import annotations

from build123d import (
    Align,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Cone,
    Cylinder,
    Locations,
    Location,
    Mode,
    Part,
    Plane,
    Rotation,
    chamfer,
    extrude,
    fillet,
)

try:
    from src import params as p
except ImportError:
    import params as p


def _position_on_front_face(part: Part, axis_z: float) -> Part:
    """Transform a clamp ring from local XY coordinates onto the +Y front face."""
    # Rotate -90 deg about X: local +Z -> global +Y, local +X -> global +X
    loc = Location((0.0, p.FLAT_FRONT_Y_OUTER, axis_z)) * Rotation(-90.0, 0.0, 0.0)
    return part.moved(loc)


def _build_clamp_ring_local(
    outer_dia: float,
    spigot_dia: float,
    inner_dia: float,
    flange_thickness: float,
    spigot_depth: float,
    bolt_count: int,
    bolt_circle_dia: float,
    bolt_start_angle: float,
    chamfer_height: float,
    ear_radius: float | None = None,
) -> Part:
    """Build a generic circular (or eared) window clamp ring in local coordinates."""
    bolt_pts = p.bolt_circle_positions(bolt_count, bolt_circle_dia, bolt_start_angle)
    total_height = spigot_depth + flange_thickness

    with BuildPart() as bp:
        # 1. Outer flange (Z = [0, flange_thickness])
        with BuildSketch(Plane.XY) as sk:
            Circle(radius=outer_dia / 2.0)
            if ear_radius is not None:
                with Locations(bolt_pts):
                    Circle(radius=ear_radius)
                # Blend concave junctions between ears and main ring
                concave_verts = [
                    v
                    for v in sk.vertices()
                    if (v.X ** 2 + v.Y ** 2) ** 0.5 < (outer_dia / 2.0 + 1.0)
                ]
                if concave_verts:
                    fillet(concave_verts, radius=3.0)
        extrude(amount=flange_thickness)

        # Light chamfer on the front outer perimeter (Z = flange_thickness)
        front_outer_edges = [
            e
            for e in bp.edges()
            if abs(e.center().Z - flange_thickness) < 1e-3
        ]
        if front_outer_edges:
            chamfer(front_outer_edges, length=0.6)

        # 2. Rear centering spigot (Z = [-spigot_depth, 0]) pressing onto glass
        Cylinder(
            radius=spigot_dia / 2.0,
            height=spigot_depth,
            align=(Align.CENTER, Align.CENTER, Align.MAX),
        )

        # 3. Clear optical/thermal aperture through-bore
        Cylinder(
            radius=inner_dia / 2.0,
            height=total_height + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.CENTER),
            mode=Mode.SUBTRACT,
        )

        # 4. 45 deg outward chamfered cone on the inner bore to prevent FOV clipping
        # Starts at Z = flange_thickness - chamfer_height and opens to Z = flange_thickness
        flare_z_start = flange_thickness - chamfer_height
        r_start = inner_dia / 2.0
        r_end = r_start + chamfer_height
        # Extend cone slightly past the front face for clean boolean subtraction
        overcut = 0.5
        with Locations([(0.0, 0.0, flare_z_start)]):
            Cone(
                bottom_radius=r_start,
                top_radius=r_end + overcut,
                height=chamfer_height + overcut,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

        # 5. 4x M3 clearance holes
        with Locations([(x, y, 0.0) for x, y in bolt_pts]):
            Cylinder(
                radius=p.FASTENER_CLEARANCE_M3 / 2.0,
                height=total_height + 2.0,
                align=(Align.CENTER, Align.CENTER, Align.CENTER),
                mode=Mode.SUBTRACT,
            )

    return bp.part


def build_optical_clamp_ring(positioned: bool = True) -> Part:
    """Build the lower Ø 52 mm optical window clamp ring."""
    ring = _build_clamp_ring_local(
        outer_dia=68.0,
        spigot_dia=p.OPTICAL_CLAMP_SPIGOT_DIA,
        inner_dia=p.OPTICAL_CLAMP_INNER_DIA,
        flange_thickness=p.OPTICAL_CLAMP_FLANGE_THICKNESS,
        spigot_depth=p.WINDOW_CLAMP_SPIGOT_DEPTH,
        bolt_count=p.OPTICAL_BOLT_COUNT,
        bolt_circle_dia=p.OPTICAL_BOLT_CIRCLE_DIA,
        bolt_start_angle=p.OPTICAL_BOLT_START_ANGLE,
        chamfer_height=p.OPTICAL_CLAMP_CHAMFER,
        ear_radius=p.OPTICAL_CLAMP_EAR_RADIUS,
    )
    if positioned:
        ring = _position_on_front_face(ring, p.OPTICAL_AXIS_Z)
    ring.label = "Optical Window Clamp Ring"
    ring.color = Color(0.92, 0.93, 0.95)
    return ring


def build_thermal_clamp_ring(positioned: bool = True) -> Part:
    """Build the upper Ø 25 mm thermal window clamp ring."""
    ring = _build_clamp_ring_local(
        outer_dia=p.THERMAL_CLAMP_OD,
        spigot_dia=p.THERMAL_CLAMP_SPIGOT_DIA,
        inner_dia=p.THERMAL_CLAMP_INNER_DIA,
        flange_thickness=p.THERMAL_CLAMP_FLANGE_THICKNESS,
        spigot_depth=p.WINDOW_CLAMP_SPIGOT_DEPTH,
        bolt_count=p.THERMAL_BOLT_COUNT,
        bolt_circle_dia=p.THERMAL_BOLT_CIRCLE_DIA,
        bolt_start_angle=p.THERMAL_BOLT_START_ANGLE,
        chamfer_height=p.THERMAL_CLAMP_CHAMFER,
        ear_radius=None,
    )
    if positioned:
        ring = _position_on_front_face(ring, p.THERMAL_AXIS_Z)
    ring.label = "Thermal Window Clamp Ring"
    ring.color = Color(0.92, 0.93, 0.95)
    return ring


if __name__ == "__main__":
    import socket

    opt_ring = build_optical_clamp_ring(positioned=True)
    therm_ring = build_thermal_clamp_ring(positioned=True)
    print(f"Optical clamp valid: {opt_ring.is_valid}, volume: {opt_ring.volume:.1f} mm^3")
    print(f"Thermal clamp valid: {therm_ring.is_valid}, volume: {therm_ring.volume:.1f} mm^3")
    try:
        with socket.create_connection(("127.0.0.1", 3939), timeout=0.15):
            viewer_ready = True
    except OSError:
        viewer_ready = False
    if viewer_ready:
        from ocp_vscode import show

        show(opt_ring, therm_ring)
