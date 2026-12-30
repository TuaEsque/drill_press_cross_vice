"""Build every part, check the assembly for collisions, and export the files.

Run:  python build.py            (all parts)
      python build.py --test     (test print only)
"""
import argparse
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from build123d import Compound, Cylinder, Part, Pos, Rot, export_step, export_stl
from manifold3d import Manifold, Mesh64

import params as p
import scales
import slides
import test_print
import vice
from features import CENTRE_LOW, block

OUT = Path(__file__).parent / "output"
MAX_OVERLAP = 1.0      # mm3, allows for the mesh tolerance on touching faces

# Print orientation for each part: rotation in degrees about X, Y and Z
UPRIGHT, UPSIDE_DOWN = (0, 0, 0), (180, 0, 0)
FLAT_DOWN = (0, -90, 0)        # puts the flat of a screw on the bed
GIB_FACE_DOWN = (0, 240, 0)    # puts the sliding face of a gib on the bed


def make_parts() -> dict[str, tuple[Part, tuple, int]]:
    """Return name: (part, print rotation, quantity)."""
    return {
        "base": (slides.base(), UPRIGHT, 1),
        "slot_block": (slides.slot_block(), UPRIGHT, 4),
        "saddle": (slides.saddle(), UPSIDE_DOWN, 1),
        "x_table": (slides.x_table(), (0, 90, 0), 1),
        "saddle_gib": (slides.saddle_gib(), GIB_FACE_DOWN, 1),
        "table_gib": (slides.table_gib(), (240, 0, 0), 1),
        "gib_screw_short": (slides.gib_screw(p.SADDLE_GIB_SCREW), FLAT_DOWN, 3),
        "gib_screw_long": (slides.gib_screw(p.TABLE_GIB_SCREW), FLAT_DOWN, 3),
        "y_screw": (slides.slide_screw(p.Y_SCREW_LENGTH), FLAT_DOWN, 1),
        "x_screw": (slides.slide_screw(p.X_SCREW_LENGTH), FLAT_DOWN, 1),
        "crank": (slides.crank(), UPSIDE_DOWN, 2),
        "grip": (slides.grip(), UPSIDE_DOWN, 2),
        "lock_nut": (slides.lock_nut(), UPRIGHT, 4),
        "x_nut": (slides.x_nut(), (0, 90, 0), 1),
        "y_nut": (slides.y_nut(), (90, 0, 0), 1),
        "vice_body": (vice.vice_body(), UPRIGHT, 1),
        "moving_jaw": (vice.moving_jaw(), UPRIGHT, 1),
        "jaw_key": (vice.jaw_key(), (90, 0, 0), 2),
        "jaw_face_v": (vice.jaw_face(True), (90, 0, 0), 1),
        "jaw_face_plain": (vice.jaw_face(False), (90, 0, 0), 1),
        "jaw_clip": (vice.jaw_clip(), (90, 0, 0), 1),
        "jaw_screw": (vice.jaw_screw(), FLAT_DOWN, 1),
        "knob": (vice.knob(), UPRIGHT, 1),
        "tommy_bar": (vice.tommy_bar(), FLAT_DOWN, 1),
        "insert": (vice.insert(), UPRIGHT, 1),
        "lock_shoe": (vice.lock_shoe(), UPRIGHT, 2),
        "x_scale": (scales.x_scale(), (-90, 0, 0), 1),
        "x_pointer": (scales.x_pointer(), (90, 0, 0), 1),
        "y_scale": (scales.y_scale(), (0, 90, 0), 1),
        "y_pointer": (scales.y_pointer(), (0, -90, 0), 1),
    }


def make_test_parts() -> dict[str, tuple[Part, tuple, int]]:
    return {
        "test_rail": (test_print.test_rail(), UPRIGHT, 1),
        "test_slide": (test_print.test_slide(), UPSIDE_DOWN, 1),
        "test_gib": (test_print.test_gib(), GIB_FACE_DOWN, 1),
        "test_screw": (test_print.test_screw(), FLAT_DOWN, 1),
        "test_nut": (test_print.test_nut(), UPRIGHT, 1),
        "test_gib_screw": (slides.gib_screw(p.SADDLE_GIB_SCREW), FLAT_DOWN, 1),
    }


# --- Assembly ----------------------------------------------------------------

def place(parts: dict, x=0.0, y=0.0, swivel=0.0, jaw=0.0) -> dict[str, Part]:
    """Place every part. `jaw` is how far the moving jaw has closed."""
    q = {name: part for name, (part, _, _) in parts.items()}
    to_front = Rot(90, 0, 0)          # local +Z points to -Y
    to_right = Rot(0, 90, 0)          # local +Z points to +X
    y_outer = -p.BASE_Y / 2 - p.CRANK_BORE
    x_outer = p.TABLE_X1 + p.CRANK_BORE
    grip_at = Pos(p.GRIP_OFFSET, 0, p.CRANK_BORE)

    fixed = {
        "base": q["base"],
        "y_screw": Pos(0, p.Y_SHOULDER + p.Y_SCREW_LENGTH, p.Y_SCREW_Z) * to_front * q["y_screw"],
        "y_crank": Pos(0, -p.BASE_Y / 2, p.Y_SCREW_Z) * to_front * q["crank"],
        "y_grip": Pos(0, -p.BASE_Y / 2, p.Y_SCREW_Z) * to_front * grip_at * q["grip"],
        "y_lock_nut": Pos(0, y_outer, p.Y_SCREW_Z) * to_front * q["lock_nut"],
        "y_scale": q["y_scale"],
    }
    for i, (sx, sy) in enumerate([(-1, -1), (-1, 1), (1, -1), (1, 1)]):
        fixed[f"slot_block_{i}"] = Pos(sx * p.TABLE_SLOT_X, sy * p.BOLT_Y, 0) * q["slot_block"]

    on_saddle = {"saddle": q["saddle"], "saddle_gib": q["saddle_gib"], "x_nut": q["x_nut"], "y_nut": q["y_nut"],
                 "x_pointer": q["x_pointer"], "y_pointer": q["y_pointer"]}
    gib_x = slides.gib_mid(p.BASE_DOVETAIL, +1) + 0.2
    for i, at in enumerate(p.GIB_SCREW_POSITIONS):
        on_saddle[f"gib_screw_short_{i}"] = Pos(gib_x, at, p.BASE_PLATE + 6) * to_right * q["gib_screw_short"]

    on_table = {
        "x_table": q["x_table"],
        "table_gib": q["table_gib"],
        "x_scale": q["x_scale"],
        "x_screw": Pos(p.X_SHOULDER - p.X_SCREW_LENGTH, 0, p.X_SCREW_Z) * to_right * q["x_screw"],
        "x_crank": Pos(p.TABLE_X1, 0, p.X_SCREW_Z) * to_right * q["crank"],
        "x_grip": Pos(p.TABLE_X1, 0, p.X_SCREW_Z) * to_right * grip_at * q["grip"],
        "x_lock_nut": Pos(x_outer, 0, p.X_SCREW_Z) * to_right * q["lock_nut"],
    }
    gib_y = slides.gib_mid(p.SADDLE_DOVETAIL, -1) - 0.2
    for i, at in enumerate(p.GIB_SCREW_POSITIONS):
        on_table[f"gib_screw_long_{i}"] = Pos(at, gib_y, p.SADDLE_WEB_TOP + 6) * to_front * q["gib_screw_long"]
    m6 = Cylinder(3, 25, align=CENTRE_LOW) + Pos(0, 0, 25) * Cylinder(5, 6, align=CENTRE_LOW)
    for i, angle in enumerate(p.SHOE_ANGLES):
        on_table[f"lock_shoe_{i}"] = Rot(0, 0, angle) * q["lock_shoe"]
        on_table[f"m6_{i}"] = Rot(0, 0, angle) * Pos(p.SHOE_BACK - 0.7, 0, p.M6_Z) * to_right * m6

    tip = Pos(0, p.PLATE_REAR + p.TIP_LENGTH + jaw, p.JAW_SCREW_Z) * to_front
    knob_at = Pos(0, 0, p.TIP_LENGTH + p.JAW_SCREW_LENGTH)
    closed = Pos(0, jaw, 0)
    on_vice = {
        "vice_body": q["vice_body"],
        "insert": q["insert"],
        "fixed_face": q["jaw_face_plain"],
        "moving_jaw": closed * q["moving_jaw"],
        "moving_face": closed * Rot(0, 0, 180) * q["jaw_face_v"],
        "jaw_clip": closed * q["jaw_clip"],
        "jaw_key_0": closed * Pos(-p.KEY_X, 0, 0) * q["jaw_key"],
        "jaw_key_1": closed * Pos(p.KEY_X, 0, 0) * q["jaw_key"],
        "jaw_screw": tip * q["jaw_screw"],
        "knob": tip * knob_at * q["knob"],
    }
    placed = dict(fixed)
    placed |= {n: Pos(0, y, 0) * s for n, s in on_saddle.items()}
    placed |= {n: Pos(x, y, 0) * s for n, s in on_table.items()}
    placed |= {n: Pos(x, y, 0) * Rot(0, 0, swivel) * s for n, s in on_vice.items()}
    return placed


# --- Checks ------------------------------------------------------------------

# Meshing threads turn with the screw, so their phase is not set in the assembly.
THREAD_PAIRS = [("y_screw", "y_nut"), ("x_screw", "x_nut"), ("jaw_screw", "vice_body"),
                ("x_screw", "x_lock_nut"), ("y_screw", "y_lock_nut"),
                ("gib_screw_short", "saddle"), ("gib_screw_long", "x_table")]


def is_thread_pair(a: str, b: str) -> bool:
    return any((a.startswith(s) and b.startswith(n)) or (b.startswith(s) and a.startswith(n))
               for s, n in THREAD_PAIRS)


def to_manifold(part: Part) -> Manifold:
    """Convert to a closed mesh. Raises an error if the mesh has holes."""
    vertices, faces = part.tessellate(0.02, 0.15)
    points = np.round([[v.X, v.Y, v.Z] for v in vertices], 4)
    points, index = np.unique(points, axis=0, return_inverse=True)   # join the faces
    triangles = index.ravel()[np.array(faces)]
    a, b, c = triangles.T
    triangles = triangles[(a != b) & (b != c) & (a != c)]
    return Manifold(Mesh64(points, triangles.astype(np.uint64)))


def find_collisions(placed: dict[str, Part]) -> list[tuple[str, str, float]]:
    bodies = {name: to_manifold(part) for name, part in placed.items()}
    boxes = {name: np.array(b.bounding_box()) for name, b in bodies.items()}
    found = []
    for a, b in combinations(bodies, 2):
        if is_thread_pair(a, b):
            continue
        if (boxes[a][:3] > boxes[b][3:]).any() or (boxes[b][:3] > boxes[a][3:]).any():
            continue
        overlap = (bodies[a] ^ bodies[b]).volume()
        if overlap > MAX_OVERLAP:
            found.append((a, b, overlap))
    return found


def drill_press() -> dict[str, Part]:
    """Solids that the vice must not touch."""
    half = p.TABLE_SIZE / 2
    table = block(-half, half, -half, half, -p.TABLE_THICKNESS, 0)
    for side in (-1, 1):
        x = side * p.TABLE_SLOT_X
        w = p.TABLE_SLOT_WIDTH / 2
        table -= block(x - w, x + w, -61.75 + w, 61.75 - w, -50, 1)
        for end in (-1, 1):
            table -= Pos(x, end * (61.75 - w), 0) * Cylinder(w, 60)
    return {"drill_table": table, "column": Pos(0, p.COLUMN_Y + 30, 0) * Cylinder(30, 600)}


def check_assembly(parts: dict) -> bool:
    t = p.TRAVEL
    states = [dict(), dict(jaw=40), dict(jaw=80)]
    states += [dict(x=x, y=y, jaw=jaw) for x in (-t, t) for y in (-t, t) for jaw in (0, 80)]
    states += [dict(swivel=a, jaw=jaw) for a in (-150, -120, -90, -60, -45, -30, 30, 45, 60, 90, 120, 150) for jaw in (0, 80)]
    states += [dict(swivel=a, x=x, jaw=80) for a in (-90, 90) for x in (-t, t)]
    ok = True
    for state in states:
        found = find_collisions(place(parts, **state) | drill_press())
        ok &= not found
        print(f"{'OK ' if not found else 'BAD'} {state or 'centred, jaws open'}", flush=True)
        for a, b, overlap in found:
            print(f"      {a} / {b}: {overlap:.1f} mm3")
    return ok


def check_fitting(parts: dict) -> bool:
    """Check the moves that put the vice on the X table."""
    table, body = parts["x_table"][0], parts["vice_body"][0]
    drop = -p.DISC_DROP
    moves = {f"vice down, {dz} mm left": Pos(0, drop, dz) * body for dz in (9, 6, 4, 2, 0)}
    moves |= {f"vice back, {dy} mm left": Pos(0, -dy, 0) * body for dy in (2, 1, 0)}
    ok = True
    for name, moved in moves.items():
        ok &= not find_collisions({"table": table, "vice": moved})
    for angle, swivel in zip(p.SHOE_ANGLES, (-45, 45)):
        turned = Rot(0, 0, swivel) * body
        for dz in (20, 10, 5, 2, 0):
            shoe = Pos(0, 0, dz) * Rot(0, 0, angle) * parts["lock_shoe"][0]
            ok &= not find_collisions({"table": table, "vice": turned, "shoe": shoe})
    lifted = find_collisions({"table": table, "vice": Pos(0, 0, 1.5) * body})
    ok &= bool(lifted)                # the rear lip must stop the vice lifting
    print(f"{'OK ' if ok else 'BAD'} vice and shoes go in, and the rear lip holds the disc")
    return ok


# --- Export ------------------------------------------------------------------

def on_bed(part: Part, rotation: tuple) -> Part:
    turned = Rot(*rotation) * part
    box = turned.bounding_box()
    return Pos(-box.center().X, -box.center().Y, -box.min.Z) * turned


def export(parts: dict, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, (part, rotation, quantity) in parts.items():
        if not part.is_valid or len(part.solids()) != 1:
            raise ValueError(f"{name} is not one valid solid")
        printable = on_bed(part, rotation)
        size = printable.bounding_box().size
        if max(size.X, size.Y, size.Z) > 250:
            raise ValueError(f"{name} does not fit the printer")
        to_manifold(printable)        # raises if the mesh has holes
        export_stl(printable, str(folder / f"{name}_x{quantity}.stl"), tolerance=0.02, angular_tolerance=0.15)
        print(f"{name:16} x{quantity}  {size.X:6.1f} x {size.Y:6.1f} x {size.Z:6.1f} mm  {part.volume * quantity / 1000:6.1f} cm3")


def export_test_plate(parts: dict, path: Path) -> None:
    """All test parts side by side in one file."""
    placed, row_x, row_y, per_row = [], 0.0, 0.0, 3
    for i, (part, rotation, _) in enumerate(parts.values()):
        if i and i % per_row == 0:
            row_x, row_y = 0.0, row_y + 45
        piece = on_bed(part, rotation)
        width = piece.bounding_box().size.X
        placed.append(Pos(row_x + width / 2, row_y, 0) * piece)
        row_x += width + 8
    export_stl(Compound(children=placed), str(path), tolerance=0.02, angular_tolerance=0.15)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="build the test print only")
    args = parser.parse_args()

    test_parts = make_test_parts()
    export(test_parts, OUT / "1_test_print")
    export_test_plate(test_parts, OUT / "1_test_print" / "all_test_parts.stl")
    if args.test:
        return 0
    parts = make_parts()
    if not (check_assembly(parts) and check_fitting(parts)):
        print("Collisions found. The vice parts were not exported.", file=sys.stderr)
        return 1
    export(parts, OUT / "2_vice_parts")
    assembly = Compound(children=[s for s in place(parts, jaw=40).values()])
    export_step(assembly, str(OUT / "cross_vice_assembly.step"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
