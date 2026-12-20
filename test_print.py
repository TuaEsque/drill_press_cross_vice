"""Small parts that prove the clearances before the long prints."""
from build123d import Part, Pos

import params as p
from features import (add_flat, along_x, block, female_profile, gib_mid, gib_profile, male_profile, prism_y,
                      thread_cutter, threaded_rod)

WIDTH, LENGTH = 40.0, 30.0
Z0, Z1 = 4.0, 4.0 + p.DOVETAIL_HEIGHT


def test_rail() -> Part:
    part = block(-34, 34, -LENGTH / 2, LENGTH / 2, 0, Z0)
    return part + prism_y(male_profile(WIDTH, Z0, Z1), -LENGTH / 2, LENGTH / 2)


def test_slide() -> Part:
    part = block(-30, 34, -LENGTH / 2, LENGTH / 2, Z0 + p.WING_LIFT, Z1 + 5)
    part -= prism_y(female_profile(WIDTH, Z0, Z1, +1), -LENGTH, LENGTH)
    start = gib_mid(WIDTH, +1) - 1
    return part - along_x(thread_cutter(p.SMALL_THREAD, 35 - start), start, 0, Z0 + 6)


def test_gib() -> Part:
    return prism_y(gib_profile(WIDTH, Z0, Z1, +1), -LENGTH / 2, LENGTH / 2)


def test_screw() -> Part:
    """40 mm of slide thread with a square head."""
    flat = p.SLIDE_THREAD.flat
    part = threaded_rod(p.SLIDE_THREAD, 40) + block(-flat, 10, -8, 8, 40, 50)
    return add_flat(part, flat)


def test_nut() -> Part:
    part = block(-10, 10, -8.25, 8.25, 0, p.NUT_LENGTH)
    return part - Pos(0, 0, -1) * thread_cutter(p.SLIDE_THREAD, p.NUT_LENGTH + 2)
