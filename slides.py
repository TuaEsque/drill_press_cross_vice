"""Base, saddle, X table and the parts that move them.

Each part is modelled in its assembled position with both slides centred.
"""
from build123d import Box, Circle, Cone, Cylinder, Part, Pos, RegularPolygon, Rot, extrude, make_hull

import params as p
from features import (CENTRE_LOW, add_flat, along_x, along_y, block, female_profile, gib_mid,
                      gib_profile, male_profile, prism_x, prism_y, thread_cutter, threaded_rod)


def base() -> Part:
    half_x, half_y = p.BASE_X / 2, p.BASE_Y / 2
    half_channel = p.CHANNEL_WIDTH / 2
    part = block(-half_x, half_x, -half_y, half_y, 0, p.BASE_PLATE)
    part += prism_y(male_profile(p.BASE_DOVETAIL, p.BASE_PLATE, p.BASE_TOP), -half_y, half_y)
    part -= block(-half_channel, half_channel, p.Y_SHOULDER, half_y + 1, 2, p.BASE_TOP + 1)
    part -= along_y(Cylinder(p.JOURNAL_D / 2 + p.BEARING_GAP, p.BEARING_LENGTH + 2, align=CENTRE_LOW),
                    y=-half_y - 1, z=p.Y_SCREW_Z)
    head_z = p.BASE_PLATE - p.BOLT_HEAD_DEPTH
    for x in (-p.TABLE_SLOT_X, p.TABLE_SLOT_X):
        for y in (-p.BOLT_Y, p.BOLT_Y):
            part -= Pos(x, y, head_z) * Cylinder(p.BOLT_HEAD_D / 2, 20, align=CENTRE_LOW)
            part -= Pos(x, y, 0) * Box(p.BOLT_SQUARE, p.BOLT_SQUARE, 20)
    # Reference line for the Y dial
    return part - block(-0.4, 0.4, -half_y - 1, -half_y + 8, p.BASE_TOP - 0.6, p.BASE_TOP + 1)


def slot_block() -> Part:
    """Round locator that fills a table slot below the base."""
    part = Cylinder(p.TABLE_SLOT_WIDTH / 2 - p.LOOSE_GAP, 8, align=CENTRE_LOW)
    part -= Cylinder(p.BOLT_HOLE / 2, 30)
    return Pos(0, 0, -8) * part


def saddle() -> Part:
    hx, hy = p.SADDLE_X / 2, p.SADDLE_Y / 2
    half_channel = p.CHANNEL_WIDTH / 2
    ear = p.NUT_EAR_WIDTH / 2 + p.LOOSE_GAP
    nut = p.NUT_LENGTH / 2 + 0.1
    part = block(-hx, hx, -hy, hy, p.BASE_PLATE + p.WING_LIFT, p.SADDLE_WEB_TOP)
    part += prism_x(male_profile(p.SADDLE_DOVETAIL, p.SADDLE_WEB_TOP, p.SADDLE_TOP), -hx, hx)
    part -= prism_y(female_profile(p.BASE_DOVETAIL, p.BASE_PLATE, p.BASE_TOP, +1), -hy - 1, hy + 1)
    part -= block(-hx - 1, hx + 1, -half_channel, half_channel, p.BASE_TOP + 1.5, p.SADDLE_TOP + 1)
    part -= block(-nut, nut, -ear, ear, p.SADDLE_TOP - p.NUT_EAR_HEIGHT, p.SADDLE_TOP + 1)
    part -= block(-ear, ear, p.Y_NUT_Y - nut, p.Y_NUT_Y + nut, p.BASE_TOP - 1, p.BASE_TOP + p.NUT_EAR_HEIGHT)
    start = gib_mid(p.BASE_DOVETAIL, +1) - 1
    for y in p.GIB_SCREW_POSITIONS:
        part -= along_x(thread_cutter(p.SMALL_THREAD, hx - start + 1), start, y, p.BASE_PLATE + 6)
    return part


def _recess() -> Part:
    """Space for the swivel disc, with a fixed lip at the rear.

    The disc drops in 3.5 mm forward, then slides back below the lip.
    """
    r, shift, low = p.DISC_R + 0.25, p.DISC_DROP, p.RECESS_Z
    top = p.TABLE_TOP + 1
    rim = p.DISC_RIM + 0.1
    forward = Pos(0, -shift, low) * Cylinder(r, top - low, align=CENTRE_LOW)
    cut = forward + Pos(0, 0, low) * Cylinder(r, rim, align=CENTRE_LOW)
    cut += block(-r, r, -shift, 0, low, low + rim)
    cut += Pos(0, 0, low + rim) * Cone(r, r - p.DISC_TAPER, p.DISC_TAPER, align=CENTRE_LOW)
    cut += Pos(0, 0, low + rim) * Cylinder(r - p.DISC_TAPER, top - low - rim, align=CENTRE_LOW)
    return cut


def _swivel_lock_cut(angle: float) -> Part:
    """Shoe pocket, M6 hole and nut slot along one radius."""
    half = p.SHOE_WIDTH / 2 + p.LOOSE_GAP
    top = p.TABLE_TOP + 1
    cut = block(45, p.SHOE_BACK, -half, half, p.RECESS_Z, top)
    cut += along_x(Cylinder(p.M6_HOLE / 2, 50, align=CENTRE_LOW), x=60, z=p.M6_Z)
    cut += along_x(Cylinder(6.5, 30, align=CENTRE_LOW), x=86, z=p.M6_Z)      # room for the screw head
    cut += block(p.M6_NUT_R, p.M6_NUT_R + p.M6_NUT, -p.M6_AF / 2, p.M6_AF / 2, p.M6_Z - 6, top)
    return Rot(0, 0, angle) * cut


def _degree_scale() -> list[Part]:
    """Marks at 5 degrees, longer at 15 and 45. The shoe pockets have none."""
    marks = []
    for angle in range(0, 360, 5):
        signed = angle - 360 if angle > 180 else angle
        if any(abs(signed - shoe) < 14 for shoe in p.SHOE_ANGLES) or -125 < signed < -55:
            continue
        inner = 56.2 if angle % 45 == 0 else 57.4 if angle % 15 == 0 else 58.8
        marks.append(Rot(0, 0, angle) * block(inner, 61.2, -0.35, 0.35, p.TABLE_TOP - 0.6, p.TABLE_TOP + 1))
    return marks


def x_table() -> Part:
    hy = p.TABLE_Y / 2
    z0 = p.SADDLE_WEB_TOP + p.WING_LIFT
    part = block(p.TABLE_X0, p.TABLE_X1, -hy, hy, z0, p.TABLE_TOP)
    part -= prism_x(female_profile(p.SADDLE_DOVETAIL, p.SADDLE_WEB_TOP, p.SADDLE_TOP, -1),
                    p.TABLE_X0 - 1, p.TABLE_X1 + 1)
    part -= _recess()
    # Bearing for the X screw. It runs inside the saddle channel.
    part += block(p.X_SHOULDER, p.TABLE_X1, -p.NUT_WIDTH / 2, p.NUT_WIDTH / 2,
                  p.BASE_TOP + 1.8, p.SADDLE_TOP + 1)
    part -= along_x(Cylinder(p.JOURNAL_D / 2 + p.BEARING_GAP, p.BEARING_LENGTH + 2, align=CENTRE_LOW),
                    x=p.X_SHOULDER - 1, z=p.X_SCREW_Z)
    for angle in p.SHOE_ANGLES:
        part -= _swivel_lock_cut(angle)
    end = gib_mid(p.SADDLE_DOVETAIL, -1) + 1
    for x in p.GIB_SCREW_POSITIONS:
        part -= along_y(thread_cutter(p.SMALL_THREAD, end + hy + 1), x, -hy - 1, p.SADDLE_WEB_TOP + 6)
    for mark in _degree_scale():
        part -= mark
    # Reference line for the X dial
    return part - block(p.TABLE_X1 - 8, p.TABLE_X1 + 1, -0.4, 0.4, p.TABLE_TOP - 0.6, p.TABLE_TOP + 1)


def _dimple() -> Part:
    return Cone(2.6, 1.1, 1.5, align=CENTRE_LOW)


def saddle_gib() -> Part:
    hy = p.SADDLE_Y / 2 - 0.5
    part = prism_y(gib_profile(p.BASE_DOVETAIL, p.BASE_PLATE, p.BASE_TOP, +1), -hy, hy)
    face = gib_mid(p.BASE_DOVETAIL, +1) + 0.6      # the flank leans, so measure at the screw height
    for y in p.GIB_SCREW_POSITIONS:
        part -= Pos(face, y, p.BASE_PLATE + 6) * (Rot(0, -90, 0) * _dimple())
    return part


def table_gib() -> Part:
    part = prism_x(gib_profile(p.SADDLE_DOVETAIL, p.SADDLE_WEB_TOP, p.SADDLE_TOP, -1),
                   p.TABLE_X0 + 0.5, p.TABLE_X1 - 0.5)
    face = gib_mid(p.SADDLE_DOVETAIL, -1) - 0.6
    for x in p.GIB_SCREW_POSITIONS:
        part -= Pos(x, face, p.SADDLE_WEB_TOP + 6) * (Rot(-90, 0, 0) * _dimple())
    return part


def gib_screw(length: float) -> Part:
    """Grub screw on +Z. The point is at z = 0 and the driver slot is at the top."""
    t, point = p.SMALL_THREAD, 3.5
    part = Cone(0.9, t.minor / 2, point, align=CENTRE_LOW)
    part += Pos(0, 0, point) * threaded_rod(t, length - point)
    part -= Pos(0, 0, length) * Box(1.8, 20, 5)
    return add_flat(part, t.flat)


def slide_screw(length: float) -> Part:
    """Lead screw on +Z: thread, bearing journal, crank drive, lock-nut thread."""
    t = p.SLIDE_THREAD
    journal = p.BEARING_LENGTH + 0.3
    drive = p.CRANK_BORE - 0.5
    shaft = journal + drive
    part = threaded_rod(t, length)
    lead = Cylinder(t.major, 1.6, align=CENTRE_LOW) - Cone(t.minor / 2, t.major / 2, 1.6, align=CENTRE_LOW)
    part -= lead
    part += Pos(0, 0, length) * Cylinder(p.JOURNAL_D / 2, shaft, align=CENTRE_LOW)
    part += Pos(0, 0, length + shaft) * threaded_rod(p.SMALL_THREAD, p.LOCK_NUT_HEIGHT + 2)
    part -= block(p.DRIVE_FLAT, 20, -20, 20, length + journal - 0.6, length + shaft)
    return add_flat(part, t.flat)


def crank() -> Part:
    """Dial and crank in one piece. The inner face is at z = 0."""
    dial_top = p.CRANK_BOSS + p.CRANK_DIAL
    part = Cylinder(7, p.CRANK_BOSS, align=CENTRE_LOW)
    part += Pos(0, 0, p.CRANK_BOSS) * Cylinder(p.DIAL_R, p.CRANK_DIAL, align=CENTRE_LOW)
    outline = Circle(12) + Pos(p.GRIP_OFFSET, 0) * Circle(p.GRIP_R)
    part += Pos(0, 0, dial_top) * extrude(make_hull(outline.edges()), p.CRANK_ARM)
    part -= Pos(p.GRIP_OFFSET, 0, dial_top - 1) * Cylinder(3.55, 20, align=CENTRE_LOW)
    bore = Cylinder(p.JOURNAL_D / 2 + 0.15, 100) - block(p.DRIVE_FLAT + 0.15, 20, -20, 20, -60, 60)
    part -= bore
    for i in range(p.DIAL_MARKS):
        length = 11 if i % 10 == 0 else 8 if i % 5 == 0 else 5
        width = 1.2 if i == 0 else 0.7
        part -= Rot(0, 0, i * 360 / p.DIAL_MARKS) * block(
            p.DIAL_R - 0.6, p.DIAL_R + 1, -width / 2, width / 2, p.CRANK_BOSS - 1, p.CRANK_BOSS + length)
    return part


def grip() -> Part:
    """Crank grip with a press-fit peg. The peg points down from z = 0."""
    return Cylinder(p.GRIP_R, 18, align=CENTRE_LOW) + Pos(0, 0, -7.5) * Cylinder(3.5, 8, align=CENTRE_LOW)


def lock_nut() -> Part:
    body = extrude(RegularPolygon(p.LOCK_NUT_AF / 2, 6, major_radius=False), p.LOCK_NUT_HEIGHT)
    return body - Pos(0, 0, -1) * thread_cutter(p.SMALL_THREAD, p.LOCK_NUT_HEIGHT + 2)


def x_nut() -> Part:
    half, ear, length = p.NUT_WIDTH / 2, p.NUT_EAR_WIDTH / 2, p.NUT_LENGTH / 2
    top = p.SADDLE_TOP - 0.2
    part = block(-length, length, -half, half, p.BASE_TOP + 1.8, top)
    part += block(-length, length, -ear, ear, p.SADDLE_TOP - p.NUT_EAR_HEIGHT + 0.2, top)
    return part - along_x(thread_cutter(p.SLIDE_THREAD, p.NUT_LENGTH + 2), x=-length - 1, z=p.X_SCREW_Z)


def y_nut() -> Part:
    half, ear = p.NUT_WIDTH / 2, p.NUT_EAR_WIDTH / 2
    y0, y1 = p.Y_NUT_Y - p.NUT_LENGTH / 2, p.Y_NUT_Y + p.NUT_LENGTH / 2
    top = p.BASE_TOP + p.NUT_EAR_HEIGHT - 0.2
    part = block(-half, half, y0, y1, 2.5, top)
    part += block(-ear, ear, y0, y1, p.BASE_TOP + 0.2, top)
    return part - along_y(thread_cutter(p.SLIDE_THREAD, p.NUT_LENGTH + 2), y=y0 - 1, z=p.Y_SCREW_Z)
