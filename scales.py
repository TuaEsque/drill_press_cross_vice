"""Stick-on travel scales and pointers.

They fit the printed base, saddle and X table, so those parts need no reprint.
Each scale is modelled in its assembled position with both slides centred.
"""
from build123d import Part, Plane, Pos, Rectangle, extrude

import params as p
from features import block, prism_x, prism_y

TICK_W = 0.6
TICK_LONG, TICK_MID, TICK_SHORT = 5.0, 3.5, 2.0
MARKED = int(p.TRAVEL)        # marked travel each way, in whole mm


# Seven-segment digits: no font is needed, so every build gives the same mesh.
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
            "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
DIGIT_W, DIGIT_GAP, STROKE = 2.2, 0.8, 0.6


def _segment(name: str, u: float, height: float):
    """One segment of a digit whose lower-left corner is at (u, 0)."""
    w, h, t = DIGIT_W, height, STROKE
    across = {"a": h - t / 2, "g": h / 2, "d": t / 2}
    upright = {"f": (0, 0.75), "b": (1, 0.75), "e": (0, 0.25), "c": (1, 0.25)}
    if name in across:
        return Pos(u + w / 2, across[name]) * Rectangle(w, t)
    side, at = upright[name]
    return Pos(u + t / 2 + side * (w - t), at * h) * Rectangle(t, h / 2 + t / 2)


def _number_width(value: int) -> float:
    digits = len(str(value))
    return digits * DIGIT_W + (digits - 1) * DIGIT_GAP


def _number(value: int, plane: Plane) -> Part:
    """Raised number, centred on the plane origin, standing out along the plane normal."""
    text, gap, h = str(value), DIGIT_GAP, p.SCALE_TEXT
    width = _number_width(value)
    faces = [_segment(seg, -width / 2 + i * (DIGIT_W + gap), h)
             for i, digit in enumerate(text) for seg in SEGMENTS[digit]]
    sketch = Pos(0, -h / 2) * faces[0].fuse(*faces[1:])
    return extrude(plane * sketch, p.SCALE_RAISE + 0.2)


def _tick_length(mm: int) -> float:
    return TICK_LONG if mm % 10 == 0 else TICK_MID if mm % 5 == 0 else TICK_SHORT


def x_scale() -> Part:
    """Strip for the front face of the X table. Its top edge is flush with the table top.

    The pointer is at X_POINTER_AT, so the mark under it shows how far the table has moved.
    """
    face, top = -p.TABLE_Y / 2, p.TABLE_TOP
    out = face - p.SCALE_PLATE
    part = block(p.X_SCALE_X0, p.X_SCALE_X1, out, face, p.X_SCALE_Z0, top)
    for travel in range(-MARKED, MARKED + 1):
        x = p.X_POINTER_AT - travel
        length = _tick_length(travel)
        part += block(x - TICK_W / 2, x + TICK_W / 2, out - p.SCALE_RAISE, out + 0.1,
                      p.X_SCALE_Z0, p.X_SCALE_Z0 + length)
        if travel % 10 == 0:
            half = _number_width(abs(travel)) / 2 + 0.5     # keep the number on the strip
            centre = min(max(x, p.X_SCALE_X0 + half), p.X_SCALE_X1 - half)
            plane = Plane(origin=(centre, out + 0.1, p.X_SCALE_Z0 + TICK_LONG + 0.8 + p.SCALE_TEXT / 2),
                          x_dir=(1, 0, 0), z_dir=(0, -1, 0))
            part += _number(abs(travel), plane)
    return part


def x_pointer() -> Part:
    """Pointer for the front face of the saddle. Its fin rises in front of the X scale."""
    x, face = p.X_POINTER_AT, -p.SADDLE_Y / 2
    fin_back = -p.TABLE_Y / 2 - p.SCALE_PLATE - p.SCALE_RAISE - 0.8
    fin_front = fin_back - 1.6
    low, arm_top = p.BASE_TOP + 1.0, p.SADDLE_WEB_TOP - 0.5
    tip = p.X_SCALE_Z0 + 1.5
    part = block(x - 3, x + 3, fin_front, face, low, arm_top)
    fin = [(x - 3, low), (x + 3, low), (x + 3, tip - 3), (x, tip), (x - 3, tip - 3)]
    return part + prism_y(fin, fin_front, fin_back)


def y_scale() -> Part:
    """Strip for the left side of the base. Its top edge is flush with the top of the base plate."""
    face, top = -p.BASE_X / 2, p.BASE_PLATE
    out = face - p.SCALE_PLATE
    part = block(out, face, -p.Y_SCALE_HALF, p.Y_SCALE_HALF, 0.5, top)
    for travel in range(-MARKED, MARKED + 1):
        length = _tick_length(travel)
        part += block(out - p.SCALE_RAISE, out + 0.1, travel - TICK_W / 2, travel + TICK_W / 2,
                      top - length, top)
        if travel % 10 == 0:
            plane = Plane(origin=(out + 0.1, travel, top - TICK_LONG - 0.8 - p.SCALE_TEXT / 2),
                          x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
            part += _number(abs(travel), plane)
    return part


def y_pointer() -> Part:
    """Pointer for the left side of the saddle. Its fin drops in front of the Y scale."""
    face = -p.SADDLE_X / 2
    fin_back = -p.BASE_X / 2 - p.SCALE_PLATE - p.SCALE_RAISE - 0.8
    fin_front = fin_back - 1.6
    low, high = p.BASE_PLATE + 2.0, p.BASE_PLATE + 8.0
    tip = p.BASE_PLATE - 1.5
    part = block(fin_front, face, -3, 3, low, high)
    fin = [(-3, high), (-3, tip + 3), (0, tip), (3, tip + 3), (3, high)]
    return part + prism_x(fin, fin_front, fin_back)
