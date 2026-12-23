"""Swivel disc, vice body, jaws and jaw screw.

Each part is modelled in its assembled position with the jaws fully open.
"""
from build123d import Axis, Box, Cone, Cylinder, Part, Polygon, Pos, Rot, extrude, fillet

import params as p
from features import CENTRE_LOW, add_flat, along_x, along_y, block, prism_y, thread_cutter, threaded_rod

BODY_Z = p.TABLE_TOP + 0.3            # clears the X table when the vice turns
FACE_Z = p.FLOOR_Z + 0.2
JAW_TOP = p.FLOOR_Z + p.JAW_HEIGHT
SLOPE_RISE = (p.KEY_FOOT - p.KEY_NECK) / 2           # height of each 45° key slope
SOCKET_TOP = p.KEY_SOCKET_Z + p.KEY_SOCKET_H + p.KEY_FOOT / 2 + p.KEY_GAP - p.KEY_ROOF_FLAT / 2
RIB_Z = SOCKET_TOP + 2.5
JAW_BACK = p.VICE_REAR - p.JAW_DEPTH + p.FACE_DEPTH      # fixed jaw, behind its face


def _disc(extra: float = 0.0) -> Part:
    low, rim, r = p.RECESS_Z, p.DISC_RIM, p.DISC_R
    part = Pos(0, 0, low) * Cylinder(r + extra, rim, align=CENTRE_LOW)
    part += Pos(0, 0, low + rim) * Cone(r, r - p.DISC_TAPER, p.DISC_TAPER, align=CENTRE_LOW)
    neck = BODY_Z - low - rim - p.DISC_TAPER
    return part + Pos(0, 0, BODY_Z - neck) * Cylinder(r - p.DISC_TAPER, neck, align=CENTRE_LOW)


def _slot_profile(x: float, top: float) -> list[tuple[float, float]]:
    """Key slot in the vice floor. A 45° slope replaces the flat lip, so it prints without support."""
    foot, neck = p.KEY_FOOT / 2 + p.KEY_GAP, p.KEY_NECK / 2 + p.KEY_GAP
    low, shoulder = p.KEY_SLOT_Z, p.KEY_SLOT_Z + p.KEY_SLOT_WALL
    return [(x - foot, low), (x + foot, low), (x + foot, shoulder), (x + neck, shoulder + SLOPE_RISE),
            (x + neck, top), (x - neck, top), (x - neck, shoulder + SLOPE_RISE), (x - foot, shoulder)]


def _socket_profile(x: float) -> list[tuple[float, float]]:
    """Key socket with a 45° roof, so it prints without support."""
    foot, half_flat = p.KEY_FOOT / 2 + p.KEY_GAP, p.KEY_ROOF_FLAT / 2
    low, wall = p.KEY_SOCKET_Z, p.KEY_SOCKET_Z + p.KEY_SOCKET_H
    return [(x - foot, low), (x + foot, low), (x + foot, wall), (x + half_flat, SOCKET_TOP),
            (x - half_flat, SOCKET_TOP), (x - foot, wall)]


def _boss_support(y0: float, y1: float) -> Part:
    """45° wedge below the jaw screw boss, so its underside prints without support."""
    r = p.SCREW_BOSS_R
    side = r / 2 ** 0.5
    z = p.JAW_SCREW_Z
    points = [(-side, z - side), (0, z - r * 2 ** 0.5), (side, z - side), (side, z), (-side, z)]
    return prism_y(points, y0, y1)


def _rib_slots(y_face: float, direction: int) -> Part:
    """Dovetail slots that hold a jaw face. `direction` points into the jaw."""
    gap, depth = p.LOOSE_GAP, p.FACE_RIB_DEPTH + 0.2
    cut = None
    for x in (-p.FACE_RIB_X, p.FACE_RIB_X):
        slot = _rib(x, y_face, direction, depth, gap, RIB_Z - 0.3, JAW_TOP + 1)
        cut = slot if cut is None else cut + slot
    return cut


def _rib(x, y_face, direction, depth, gap, z0, z1) -> Part:
    neck, wide = p.FACE_RIB_NECK / 2 + gap, p.FACE_RIB_WIDE / 2 + gap
    y0, y1 = y_face - 0.01 * direction, y_face + depth * direction
    profile = Polygon((x - neck, y0), (x + neck, y0), (x + wide, y1), (x - wide, y1), align=None)
    return Pos(0, 0, z0) * extrude(profile, z1 - z0, dir=(0, 0, 1))


def vice_body() -> Part:
    hx = p.VICE_X / 2
    boss_y = p.VICE_FRONT - p.SCREW_BOSS
    floor = block(-hx, hx, p.VICE_FRONT, p.VICE_REAR, BODY_Z, JAW_TOP)
    floor = fillet(floor.edges().filter_by(Axis.Z), 5)
    part = floor - block(-hx - 1, hx + 1, p.PLATE_REAR, JAW_BACK, p.FLOOR_Z, JAW_TOP + 1)
    part += _disc()
    part += along_y(Cylinder(p.SCREW_BOSS_R, p.SCREW_BOSS + 1, align=CENTRE_LOW), y=boss_y, z=p.JAW_SCREW_Z)
    part += _boss_support(boss_y, p.VICE_FRONT + 1)
    part -= along_y(thread_cutter(p.JAW_THREAD, p.SCREW_BOSS + p.SCREW_PLATE + 2), y=boss_y - 1, z=p.JAW_SCREW_Z)
    part -= _rib_slots(JAW_BACK, +1)

    rear = p.VICE_REAR + 1
    for x in (-p.KEY_X, p.KEY_X):
        part -= prism_y(_slot_profile(x, p.KEY_SOCKET_Z + 1), p.PLATE_REAR, rear)
        # Tunnel through the fixed jaw, so the keys can go in from the rear
        part -= prism_y(_socket_profile(x), JAW_BACK - 1, rear)

    part -= Pos(0, 0, p.FLOOR_Z - p.INSERT_DEPTH) * Cylinder(p.INSERT_R, 20, align=CENTRE_LOW)
    for side in (-1, 1):      # swivel pointers
        part -= Pos(side * hx, 0, p.FLOOR_Z) * (Rot(0, 45, 0) * Box(2, 1.0, 40))
    for mark in _jaw_ruler():
        part -= mark
    return part


def _jaw_ruler() -> list[Part]:
    """Grooves on top of the fixed jaw every 5 mm from the vice centre, and a centre mark at the front."""
    depth, top = 0.6, JAW_TOP
    marks = []
    for x in range(-45, 50, 5):
        length = 11 if x == 0 else 7 if x % 10 == 0 else 4
        half = 0.5 if x == 0 else 0.35
        marks.append(block(x - half, x + half, p.VICE_REAR - length, p.VICE_REAR + 1, top - depth, top + 1))
    marks.append(block(-0.5, 0.5, p.VICE_FRONT - 1, p.VICE_FRONT + 7, top - depth, top + 1))
    return marks


def moving_jaw() -> Part:
    hx = p.VICE_X / 2 - 0.2
    front, back = p.PLATE_REAR, p.PLATE_REAR + p.JAW_DEPTH - p.FACE_DEPTH
    part = block(-hx, hx, front, back, FACE_Z, JAW_TOP)
    part -= along_y(Cylinder(p.TIP_D / 2 + 0.25, p.TIP_LENGTH + 1.3, align=CENTRE_LOW),
                    y=front - 1, z=p.JAW_SCREW_Z)
    clip_y = front + p.TIP_GROOVE_AT
    part -= block(-12.2, 12.2, clip_y, clip_y + p.TIP_GROOVE_W, p.JAW_SCREW_Z - 8, JAW_TOP + 1)
    part -= _rib_slots(back, -1)
    neck = p.KEY_NECK / 2 + p.KEY_GAP
    for x in (-p.KEY_X, p.KEY_X):
        part -= block(x - neck, x + neck, front + 2, back + 1, FACE_Z - 1, p.KEY_SOCKET_Z + 1)
        part -= prism_y(_socket_profile(x), front + 2, back + 1)
    return part


def jaw_key() -> Part:
    """Key at x = 0. It holds the moving jaw down on the floor.

    The lower foot matches the 45° slopes of the floor slot, with KEY_GAP square to each face.
    """
    y0 = p.PLATE_REAR + 2.2
    neck, foot, gap = p.KEY_NECK / 2, p.KEY_FOOT / 2, p.KEY_GAP
    jaw_end = p.PLATE_REAR + p.JAW_DEPTH - p.FACE_DEPTH - 0.2
    low = p.KEY_SLOT_Z + 0.2
    shoulder = p.KEY_SLOT_Z + p.KEY_SLOT_WALL + gap - gap * 2 ** 0.5
    lower_top = shoulder + SLOPE_RISE
    lower = [(-foot, low), (foot, low), (foot, shoulder), (neck, lower_top), (-neck, lower_top), (-foot, shoulder)]
    part = prism_y(lower, y0, y0 + p.KEY_LENGTH)
    part += block(-neck, neck, y0, jaw_end, lower_top - 1, p.KEY_SOCKET_Z + 1)
    return part + block(-foot, foot, y0, jaw_end, p.KEY_SOCKET_Z + 0.2, p.KEY_SOCKET_Z + p.KEY_SOCKET_H - 0.2)


def jaw_face(grooves: bool) -> Part:
    """Replaceable face, placed on the fixed jaw."""
    hx, front = p.VICE_X / 2 - 0.2, p.JAW_OPENING / 2
    part = block(-hx, hx, front, front + p.FACE_DEPTH, FACE_Z, JAW_TOP)
    for x in (-p.FACE_RIB_X, p.FACE_RIB_X):
        part += _rib(x, front + p.FACE_DEPTH, +1, p.FACE_RIB_DEPTH, 0, RIB_Z, JAW_TOP - 0.5)
    if grooves:
        side = 2.5 * 2 ** 0.5
        part -= Pos(0, front, p.FLOOR_Z + 22) * (Rot(45, 0, 0) * Box(300, side, side))
        part -= Pos(0, front, p.FLOOR_Z + 20) * (Rot(0, 0, 45) * Box(side, side, 100))
    return part


def jaw_clip() -> Part:
    """Fork that holds the end of the jaw screw in the moving jaw."""
    y0 = p.PLATE_REAR + p.TIP_GROOVE_AT + 0.2
    thick, gap = p.TIP_GROOVE_W - 0.4, p.TIP_GROOVE_D / 2 + 0.25
    part = block(-12, 12, y0, y0 + thick, p.JAW_SCREW_Z - 7.7, JAW_TOP - 0.5)
    part -= block(-gap, gap, y0 - 1, y0 + thick + 1, p.JAW_SCREW_Z - 10, p.JAW_SCREW_Z)
    part -= along_y(Cylinder(gap, thick + 2, align=CENTRE_LOW), y=y0 - 1, z=p.JAW_SCREW_Z)
    return part - along_y(Cylinder(2, thick + 2, align=CENTRE_LOW), y=y0 - 1, z=JAW_TOP - 5)


def jaw_screw() -> Part:
    """Jaw screw on +Z: tip, thread, then the end that holds the knob."""
    t = p.JAW_THREAD
    end = p.TIP_LENGTH + p.JAW_SCREW_LENGTH
    groove = p.TIP_LENGTH - p.TIP_GROOVE_AT - p.TIP_GROOVE_W
    plain = Cylinder(p.TIP_D / 2, p.TIP_LENGTH, align=CENTRE_LOW)
    plain -= Pos(0, 0, groove) * (Cylinder(20, p.TIP_GROOVE_W, align=CENTRE_LOW)
                                  - Cylinder(p.TIP_GROOVE_D / 2, p.TIP_GROOVE_W, align=CENTRE_LOW))
    handle = Pos(0, 0, end) * Cylinder(t.major / 2, p.KNOB_LENGTH, align=CENTRE_LOW)
    handle -= along_x(Cylinder(p.TOMMY_D / 2 + 0.15, 60), z=end + p.KNOB_LENGTH / 2)
    # Turn the thread 7 degrees so its seam is clear of the flat, then cut each section alone
    thread = Pos(0, 0, p.TIP_LENGTH) * Rot(0, 0, 7) * threaded_rod(t, p.JAW_SCREW_LENGTH)
    return add_flat(thread, t.flat) + add_flat(plain, t.flat) + add_flat(handle, t.flat)


def knob() -> Part:
    """Knob on +Z. The flat in the bore matches the flat on the screw."""
    t = p.JAW_THREAD
    part = Cylinder(p.KNOB_R, p.KNOB_LENGTH, align=CENTRE_LOW)
    for i in range(10):
        part -= Rot(0, 0, 18 + i * 36) * (Pos(p.KNOB_R + 2.5, 0, 0) * Cylinder(4, 100))
    bore = Cylinder(t.major / 2 + 0.15, 100) - block(-30, -t.flat - 0.15, -30, 30, -60, 60)
    part -= bore
    return part - along_x(Cylinder(p.TOMMY_D / 2 + 0.15, 60), z=p.KNOB_LENGTH / 2)


def tommy_bar() -> Part:
    part = Cylinder(p.TOMMY_D / 2, 70) + Pos(0, 0, 35) * Cylinder(6, 4)
    return add_flat(part, 3.2)


def insert() -> Part:
    """Replaceable drill-through disc."""
    z = p.FLOOR_Z - p.INSERT_DEPTH
    part = Pos(0, 0, z) * Cylinder(p.INSERT_R - 0.15, p.INSERT_DEPTH - 0.1, align=CENTRE_LOW)
    return part - Pos(p.INSERT_R, 0, p.FLOOR_Z) * Cylinder(3, 30)


def lock_shoe() -> Part:
    """Shoe that pushes on the disc taper. It is on the +X radius here."""
    half, rim_top = p.SHOE_WIDTH / 2, p.RECESS_Z + p.DISC_RIM
    part = block(48, p.SHOE_BACK - 0.7, -half, half, p.RECESS_Z + 0.3, p.TABLE_TOP - 0.2)
    part -= _disc()
    # Clear the straight rim, so only the taper touches
    part -= Pos(0, 0, p.RECESS_Z) * Cylinder(p.DISC_R + 0.5, p.DISC_RIM + 0.5, align=CENTRE_LOW)
    # Remove the piece on top of the disc neck
    return part - Pos(0, 0, rim_top) * Cylinder(p.DISC_R - p.DISC_TAPER + 0.3, 20, align=CENTRE_LOW)
