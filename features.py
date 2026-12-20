"""Shared geometry: dovetails, threads and simple blocks."""
from math import radians, tan

from build123d import (Align, Box, BuildLine, BuildPart, BuildSketch, Cylinder, Helix,
                       Part, Plane, Polygon, Polyline, Pos,
                       Rot, SweepFrame, extrude, make_face, sweep)

import params as p
from params import Thread

CENTRE_LOW = (Align.CENTER, Align.CENTER, Align.MIN)


def block(x0, x1, y0, y1, z0, z1) -> Part:
    """A box given by its limits."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def prism_y(points, y0, y1) -> Part:
    """Extrude (x, z) points along Y."""
    plane = Plane(origin=(0, y0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * Polygon(*points, align=None), -(y1 - y0))


def prism_x(points, x0, x1) -> Part:
    """Extrude (y, z) points along X."""
    plane = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * Polygon(*points, align=None), x1 - x0)


def run(height: float) -> float:
    """Horizontal run of a dovetail flank over a height."""
    return height / tan(radians(p.DOVETAIL_ANGLE))


def male_profile(width: float, z0: float, z1: float, below: float = 0.0):
    """Dovetail, widest at z1. `below` extends it down for a clean union."""
    top, low = width / 2, width / 2 - run(z1 - z0)
    points = [(-low, z0), (low, z0), (top, z1), (-top, z1)]
    if below:
        points = [(-low, z0 - below), (low, z0 - below), *points[1:], (-low, z0)]
    return points


def female_profile(width: float, z0: float, z1: float, gib_side: int, below: float = 1.0):
    """Groove for a male dovetail, with room for a gib on one side (+1 or -1)."""
    half = width / 2 + p.SLIDE_GAP
    gib = half + p.GIB_THICKNESS + p.GIB_PLAY
    right, left = (gib, half) if gib_side > 0 else (half, gib)
    low, drop = z0 - below, run(z1 - z0 + below)
    return [(-(left - drop), low), (right - drop, low), (right, z1), (-left, z1)]


def gib_profile(width: float, z0: float, z1: float, gib_side: int):
    """Gib strip that sits against the dovetail flank."""
    low, high = z0 + p.WING_LIFT + 0.3, z1 - 0.3
    inner_high = width / 2 + p.SLIDE_GAP - run(z1 - high)
    inner_low = width / 2 + p.SLIDE_GAP - run(z1 - low)
    points = [(inner_low, low), (inner_low + p.GIB_THICKNESS, low),
              (inner_high + p.GIB_THICKNESS, high), (inner_high, high)]
    return points if gib_side > 0 else [(-x, z) for x, z in reversed(points)]


def gib_mid(width: float, gib_side: int) -> float:
    """Outer face of the gib at half height."""
    half = width / 2 + p.SLIDE_GAP - run(p.DOVETAIL_HEIGHT / 2) + p.GIB_THICKNESS
    return gib_side * half


def threaded_rod(t: Thread, length: float, radial: float = 0.0, axial: float = 0.0) -> Part:
    """Threaded rod on +Z from z = 0. The gaps make it into a nut cutter."""
    core_r = t.minor / 2 + radial
    tip_r = t.major / 2 + radial
    sink = 0.4                # overlap into the core for a clean union
    slope = (t.root - t.crest) / 2 / t.depth
    root = t.root / 2 + axial + slope * sink
    crest = t.crest / 2 + axial
    start = -1.5 * t.pitch
    turns_length = length + 3 * t.pitch
    with BuildPart() as tooth:
        with BuildLine():
            path = Helix(t.pitch, turns_length, core_r - sink, center=(0, 0, start))
        with BuildSketch(Plane(origin=(0, 0, start), x_dir=(1, 0, 0), z_dir=(0, -1, 0))):
            with BuildLine():
                Polyline((core_r - sink, -root), (tip_r, -crest), (tip_r, crest),
                         (core_r - sink, root), close=True)
            make_face()
        sweep(path=path, frame=SweepFrame.FRENET)
    core = Pos(0, 0, start - t.pitch) * Cylinder(core_r, turns_length + 2 * t.pitch, align=CENTRE_LOW)
    size = 4 * tip_r
    rod = core + tooth.part
    rod -= Pos(0, 0, length) * Box(size, size, 5 * t.pitch, align=CENTRE_LOW)
    rod -= Pos(0, 0, -5 * t.pitch) * Box(size, size, 5 * t.pitch, align=CENTRE_LOW)
    return rod


def thread_cutter(t: Thread, length: float) -> Part:
    """Tool that cuts a nut thread with printing clearance."""
    return threaded_rod(t, length, p.THREAD_GAP, p.THREAD_AXIAL_GAP)


def add_flat(part: Part, distance: float) -> Part:
    """Cut a printing flat on the -X side of a part on the Z axis.

    The CAD kernel can skip this cut on a threaded part without an error, so check it.
    """
    box = part.bounding_box()
    cut = part - block(box.min.X - 1, -distance, box.min.Y - 1, box.max.Y + 1, box.min.Z - 1, box.max.Z + 1)
    if cut.bounding_box().min.X < -distance - 0.01:
        raise ValueError("the printing flat was not cut")
    return cut


def along_x(part: Part, x=0.0, y=0.0, z=0.0) -> Part:
    """Move a part from its +Z axis to the +X axis."""
    return Pos(x, y, z) * (Rot(0, 90, 0) * part)


def along_y(part: Part, x=0.0, y=0.0, z=0.0) -> Part:
    """Move a part from its +Z axis to the +Y axis."""
    return Pos(x, y, z) * (Rot(-90, 0, 0) * part)
