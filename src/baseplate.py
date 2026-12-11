"""Part 1: Seawater-resistant aluminum baseplate (EN AW-5754 / AlMg3).

Coordinate frame:
    - Top mating face sits at Z = 0.0 mm (flush with outer housing bottom face).
    - Plate body occupies Z = [-BASEPLATE_THICKNESS, 0.0].
"""

from __future__ import annotations

from build123d import (
    Align,
    Axis,
    BuildPart,
    Color,
    Cylinder,
    Locations,
    Mode,
    Part,
    chamfer,
)

try:
    from src import params as p
except ImportError:
    import params as p


def build_baseplate() -> Part:
    """Build the CNC-machined circular aluminum baseplate."""
    t = p.BASEPLATE_THICKNESS

    flange_bolt_pts = p.bolt_circle_positions(
        p.FLANGE_BOLT_COUNT,
        p.FLANGE_BOLT_CIRCLE_DIA,
        p.FLANGE_BOLT_START_ANGLE,
    )
    sled_bolt_pts = p.bolt_circle_positions(
        p.SLED_BOLT_COUNT,
        p.SLED_BOLT_CIRCLE_DIA,
        p.SLED_BOLT_START_ANGLE,
    )
    hx = p.MAST_BRACKET_SPACING_X / 2.0
    hy = p.MAST_BRACKET_SPACING_Y / 2.0
    mast_bracket_pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]

    with BuildPart() as bp:
        # Main circular disc spanning Z = [-t, 0]
        Cylinder(
            radius=p.BASEPLATE_OD / 2.0,
            height=t,
            align=(Align.CENTER, Align.CENTER, Align.MAX),
        )

        # Light perimeter chamfers on top and bottom outer edges
        outer_edges = [
            e
            for e in bp.edges()
            if e.geom_type.name == "CIRCLE" and abs(e.radius - p.BASEPLATE_OD / 2.0) < 0.1
        ]
        if outer_edges and p.BASEPLATE_EDGE_CHAMFER > 0:
            chamfer(outer_edges, length=p.BASEPLATE_EDGE_CHAMFER)

        # 6x M4 through-holes on Ø 142 mm bolt circle (housing flange attachment)
        with Locations([(x, y, -t / 2.0) for x, y in flange_bolt_pts]):
            Cylinder(
                radius=p.FASTENER_CLEARANCE_M4 / 2.0,
                height=t + 2.0,
                align=(Align.CENTER, Align.CENTER, Align.CENTER),
                mode=Mode.SUBTRACT,
            )

        # 1x M16 IP68 cable gland through-hole (offset under PoE splitter)
        with Locations([(p.CABLE_GLAND_POS[0], p.CABLE_GLAND_POS[1], -t / 2.0)]):
            Cylinder(
                radius=p.CABLE_GLAND_HOLE_DIA / 2.0,
                height=t + 2.0,
                align=(Align.CENTER, Align.CENTER, Align.CENTER),
                mode=Mode.SUBTRACT,
            )

        # 1x M12 IP68 ePTFE pressure-equalization vent through-hole
        with Locations([(p.VENT_POS[0], p.VENT_POS[1], -t / 2.0)]):
            Cylinder(
                radius=p.VENT_HOLE_DIA / 2.0,
                height=t + 2.0,
                align=(Align.CENTER, Align.CENTER, Align.CENTER),
                mode=Mode.SUBTRACT,
            )

        # 4x M4 blind tapped holes from top face (Z = 0 down) for internal sled
        sled_depth = min(p.SLED_BOLT_DEPTH, t - 1.2)
        with Locations([(x, y, 0.0) for x, y in sled_bolt_pts]):
            Cylinder(
                radius=p.FASTENER_TAP_DRILL_M4 / 2.0,
                height=sled_depth,
                align=(Align.CENTER, Align.CENTER, Align.MAX),
                mode=Mode.SUBTRACT,
            )

        # 4x M6 blind tapped holes from underside (Z = -t up) for mast bracket
        mast_depth = min(p.MAST_BRACKET_BOLT_DEPTH, t - 1.2)
        with Locations([(x, y, -t) for x, y in mast_bracket_pts]):
            Cylinder(
                radius=p.FASTENER_TAP_DRILL_M6 / 2.0,
                height=mast_depth,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

    part = bp.part
    part.label = "Aluminum Baseplate"
    part.color = Color(0.75, 0.78, 0.82)
    return part


if __name__ == "__main__":
    import socket

    baseplate = build_baseplate()
    print(f"Baseplate valid: {baseplate.is_valid}, volume: {baseplate.volume:.1f} mm^3")
    try:
        with socket.create_connection(("127.0.0.1", 3939), timeout=0.15):
            viewer_ready = True
    except OSError:
        viewer_ready = False
    if viewer_ready:
        from ocp_vscode import show

        show(baseplate)
