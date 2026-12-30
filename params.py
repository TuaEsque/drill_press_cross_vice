"""All dimensions for the printed cross vice, in millimetres.

Origin: top of the drill press table, under the spindle.
+X is right, +Y is towards the column, +Z is up.
"""
from dataclasses import dataclass

# --- Drill press (measured) --------------------------------------------------
TABLE_SIZE = 161.5
TABLE_THICKNESS = 15.0
TABLE_SLOT_WIDTH = 19.0
TABLE_SLOT_X = 50.25          # centre of each slot from the table centre
TABLE_TO_CHUCK = 188.0
COLUMN_Y = 104.0              # front face of the column

# --- Fits: change these after the test print ---------------------------------
SLIDE_GAP = 0.15              # each sliding dovetail flank
GIB_PLAY = 0.40               # room behind the gib for adjustment
THREAD_GAP = 0.25             # radial gap in printed threads
THREAD_AXIAL_GAP = 0.15       # each side of the thread tooth
LOOSE_GAP = 0.20              # each side, for parts placed by hand
BEARING_GAP = 0.20            # radial gap round a turning shaft


@dataclass(frozen=True)
class Thread:
    """A printable trapezoid thread."""
    major: float
    pitch: float
    depth: float
    crest: float              # width of the tooth at its tip
    root: float               # width of the tooth at its base
    flat: float               # distance from the axis to the printing flat

    @property
    def minor(self) -> float:
        return self.major - 2 * self.depth


SLIDE_THREAD = Thread(major=12, pitch=4, depth=1.5, crest=0.9, root=3.1, flat=3.8)
JAW_THREAD = Thread(major=20, pitch=4, depth=1.8, crest=0.8, root=3.2, flat=7.6)
SMALL_THREAD = Thread(major=8, pitch=2, depth=0.8, crest=0.4, root=1.6, flat=3.0)

# --- Slides ------------------------------------------------------------------
TRAVEL = 30.0                 # each way from centre, on both axes
DOVETAIL_HEIGHT = 10.0
DOVETAIL_ANGLE = 60.0         # flank angle from horizontal
GIB_THICKNESS = 4.0           # measured horizontally
WING_LIFT = 0.5               # gap below the wings; load rests on the dovetail
CHANNEL_WIDTH = 22.0          # screw channel in the base and the saddle
NUT_WIDTH = 20.0
NUT_EAR_WIDTH = 30.0
NUT_EAR_HEIGHT = 5.0
NUT_LENGTH = 24.0

BASE_X, BASE_Y = 128.0, 160.0
BASE_PLATE = 10.0
BASE_DOVETAIL = 78.0          # widest part
BASE_TOP = BASE_PLATE + DOVETAIL_HEIGHT
BOLT_Y = 45.0
BOLT_HEAD_D, BOLT_HEAD_DEPTH = 21.4, 5.3    # M8 coach bolt, DIN 603
BOLT_SQUARE = 8.9
BOLT_HOLE = 8.6

SADDLE_X, SADDLE_Y = 102.0, 100.0
SADDLE_WEB = 8.0
SADDLE_WEB_TOP = BASE_TOP + SADDLE_WEB
SADDLE_TOP = SADDLE_WEB_TOP + DOVETAIL_HEIGHT
SADDLE_DOVETAIL = 70.0

TABLE_X0, TABLE_X1 = -60.0, 82.0            # X table ends
TABLE_Y = 124.0
TABLE_WEB = 4.0
RECESS_Z = SADDLE_TOP + TABLE_WEB
DISC_HEIGHT = 8.0
TABLE_TOP = RECESS_Z + DISC_HEIGHT

# --- Slide screws ------------------------------------------------------------
Y_SCREW_Z = 11.0
X_SCREW_Z = 29.75
Y_NUT_Y = 32.0                # nut centre on the saddle
BEARING_LENGTH = 18.0
Y_SHOULDER = -BASE_Y / 2 + BEARING_LENGTH   # inner face of the Y bearing
X_SHOULDER = TABLE_X1 - BEARING_LENGTH
Y_SCREW_LENGTH = 138.0
X_SCREW_LENGTH = 112.0
JOURNAL_D = 8.8
DRIVE_FLAT = 3.2              # second flat, turns the crank
CRANK_BOSS, CRANK_DIAL, CRANK_ARM = 2.0, 15.0, 8.0
CRANK_BORE = CRANK_BOSS + CRANK_DIAL + CRANK_ARM
DIAL_R = 16.0
DIAL_MARKS = 40
GRIP_OFFSET = 20.0
GRIP_R = 6.0
LOCK_NUT_AF, LOCK_NUT_HEIGHT = 13.0, 7.0

# --- Gib screws --------------------------------------------------------------
GIB_SCREW_POSITIONS = (-30.0, 0.0, 30.0)
SADDLE_GIB_SCREW = 13.0
TABLE_GIB_SCREW = 28.0

# --- Swivel ------------------------------------------------------------------
DISC_R = 55.0
DISC_TAPER = 3.0              # the rim is 3 mm smaller at the top
DISC_RIM = 4.0                # straight part of the rim
DISC_DROP = 3.5               # forward shift that clears the rear lip
SHOE_ANGLES = (-45.0, -135.0)
SHOE_WIDTH = 18.0
SHOE_BACK = 64.0              # radius of the back of the shoe pocket
M6_HOLE, M6_AF, M6_NUT = 6.6, 10.3, 5.6
M6_Z = 45.0
M6_NUT_R = 70.0

# --- Vice --------------------------------------------------------------------
VICE_X = 100.0
VICE_FLOOR = 9.0
FLOOR_Z = TABLE_TOP + VICE_FLOOR
JAW_HEIGHT = 40.0
JAW_DEPTH = 20.0              # includes the replaceable face
JAW_OPENING = 80.0
FACE_DEPTH = 5.0
SCREW_PLATE = 15.0
SCREW_BOSS = 10.0
SCREW_BOSS_R = 16.0
VICE_REAR = JAW_OPENING / 2 + JAW_DEPTH
PLATE_REAR = -JAW_OPENING / 2 - JAW_DEPTH
VICE_FRONT = PLATE_REAR - SCREW_PLATE
JAW_SCREW_Z = FLOOR_Z + 19.0

KEY_X = 28.0                  # key slot centres
KEY_NECK, KEY_FOOT = 8.0, 16.0
KEY_GAP = 0.3                 # each side of a key
KEY_SLOT_Z = TABLE_TOP + 1.5
KEY_SLOT_WALL = 1.0           # straight part of the slot; a 45° slope runs from it to the neck
KEY_SOCKET_Z = FLOOR_Z + 3.0
KEY_SOCKET_H = 4.5            # straight part of the socket; a 45° roof is above it
KEY_ROOF_FLAT = 3.0           # width of the bridge at the top of the roof
KEY_LENGTH = 38.0

TIP_D, TIP_LENGTH = 15.6, 10.0
TIP_GROOVE_D, TIP_GROOVE_W = 11.0, 3.6
TIP_GROOVE_AT = 3.0           # from the front of the moving jaw
JAW_SCREW_LENGTH = 108.0
KNOB_R, KNOB_LENGTH = 18.0, 18.0
TOMMY_D = 8.0

INSERT_R, INSERT_DEPTH = 15.0, 6.0
FACE_RIB_X = 34.0
FACE_RIB_NECK, FACE_RIB_WIDE, FACE_RIB_DEPTH = 10.0, 14.0, 3.0

# --- Reference scales ---------------------------------------------------------
SCALE_PLATE = 1.2             # strip thickness
SCALE_RAISE = 0.6             # height of the raised marks and numbers
SCALE_TEXT = 3.5              # number height
X_POINTER_AT = 20.0           # X pointer, from the saddle centre; clear of the Y crank
X_SCALE_X0, X_SCALE_X1 = -12.0, 51.0       # strip ends on the X table front; clear of the M6 screw
X_SCALE_Z0 = TABLE_TOP - 9.5               # clear of the X gib screws
Y_SCALE_HALF = 33.0
