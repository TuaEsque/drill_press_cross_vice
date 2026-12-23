# Printed cross vice: design

Status: approved and modelled. Date: 2026-12-20.

## Purpose

A PETG cross vice for a small drill press. It holds small pieces of pine, ply and MDF for prototype work. If it proves useful, a metal vice will replace it.

## Goals

- Move the work on X and Y with handles, like a milling machine.
- Turn the vice at least 180° and lock it.
- Print as many parts as possible.
- Give the largest practical work area.

## Not included

- Milling. Side loads are too high for this vice and for the drill chuck.
- Metalwork with large drill bits.
- Moving the motor head of the drill press.

## Measurements

| Item | Value |
|---|---|
| Table | 161.5 × 161.5 mm |
| Slots | 19 mm wide, 21 mm from the table side, 100.5 mm between centres |
| Table (lowest) to chuck | 188 mm |
| Chuck centre to column | 104 mm |
| Chuck travel | 50 mm |
| Table thickness, with ribs | 15 mm |
| Clearance below the table (lowest) | 70 mm |
| Largest drill bit | 13 mm |

Assumption: the chuck centre is above the centre of the table.

## Approaches

| Approach | Result |
|---|---|
| A: separate layers on the table | Not chosen. Only ~108 mm of clear height. |
| B: low design on the table, swivel inside the X table | **Chosen.** 129 mm of clear height. |
| A or B on the machine base | Not chosen. Most bits cannot reach the work with 50 mm of chuck travel, unless the motor head moves. |

## Main dimensions

| Item | Value |
|---|---|
| Work floor above table | 59 mm |
| Total height | 99 mm |
| Jaws | 100 mm wide, 40 mm deep |
| Jaw opening | 80 mm |
| X and Y travel | 60 mm each (30 mm each way) |
| Swivel | 150° each way with Y centred; the vice knob must not point at the column |

## Printed parts

| Part | Size and function |
|---|---|
| Base | 128 × 160 × 20 mm. Carries the Y dovetail and the Y screw. |
| Slot blocks (4) | Fill the 19 mm table slots and centre the base. |
| Saddle | 102 × 100 × 27.5 mm. Runs on the base and carries the X dovetail. |
| X table | 142 × 124 × 21.5 mm. Has an 8 mm deep recess for the swivel disc. |
| Vice body | 100 × 135 mm, with a 110 mm swivel disc below. The floor is 9 mm thick, and 17 mm over the disc. |
| Moving jaw | Two keys run in floor slots and stop it lifting. The slots have 45° slopes, not flat lips. |
| Jaw faces (2) | Slide in, so they are replaceable. One has V-grooves. |
| Centre insert | Replaceable drill-through area. |
| X and Y screws (2) | 12 mm diameter, 4 mm pitch. Same thread for both. |
| Jaw screw | 20 mm diameter, 4 mm pitch. |
| Gibs (2) | Straight strips. Three printed screws push on each one to remove play. |
| Dials and handles | 40 marks for each turn. One mark is 0.1 mm. |
| Lock nuts and jaw clip | Hold the screws in place. |
| Travel scales and pointers (2 sets) | Stick on. 1 mm marks, numbered every 10 mm. They fit the printed base, saddle and X table. |
| Jaw ruler | Grooves on top of the fixed jaw every 5 mm from the vice centre, and a centre mark on the front. |

## Metal parts

- 4 × M8 coach bolts, 40 mm, with washers and nuts. The heads sit flush, so the saddle passes over them.
- 2 × M6 socket head screws, 25 mm, with nuts. They lock the swivel.

## How the swivel locks

The edge of the disc is tapered. A fixed lip holds the rear edge. At the front, the two M6 screws push printed shoes against the taper. This pulls the disc down and locks it at any angle. To remove the vice, release the screws, lift out the two shoes, then slide the disc 3.5 mm forward.

## Print rules

- The load must pull along the layers, not pull them apart.
- Screws print flat, on one flat side.
- The base needs no supports.
- The X table prints on its end.
- The saddle prints upside down. Supports touch only faces that do not slide.
- The vice body needs supports only under the flat overhang around the disc. The key slots, key sockets and jaw screw boss use 45° slopes, so they need none.

## Build order

1. **Test print:** a short dovetail with a gib, and a short 12 mm screw with a nut. This sets the clearances.
2. Base, saddle and Y screw. Check the slide on the drill press.
3. X table, X screw and swivel lock.
4. Vice body, jaws and jaw screw.

## Limits

- Use it for drilling only.
- Always bolt the vice to the table.
- Put scrap wood below the work and set the depth stop. The slide screws are below the vice floor.
- Expect some play in the screws. Always approach a position from the same direction.
- Release the jaws after use. PETG slowly changes shape under load.
- Estimated jaw spread is ~0.5 mm at 300 N of clamping force. Tests will confirm this.

## Changes since approval

- The vice floor is 4 mm thicker. The first 5 mm floor was too flexible where it passes the edge of the disc.
- Side screws replace the tapered gibs. They are simpler to print and to adjust.
- There are no covers for the slide screws. The X table covers most of the slide. Brush out the dust.

## Changes after the first build (2026-12-23)

The first vice body printed with loose strands under the flat T-slot lips, the jaw-key tunnel and the jaw screw boss. The strands stopped the jaw keys from going in.

- **Key slots:** a 45° slope replaces each flat lip. The jaw keys have the same slope, with a 0.3 mm gap on each face.
- **Key sockets and tunnel:** a 45° roof with a 3 mm bridge at the top replaces the 16.6 mm flat ceiling.
- **Jaw screw boss:** a 45° wedge fills the space below it.
- **Jaw face ribs:** they start 6.8 mm higher, to clear the new socket roofs. Reprint both jaw faces.
- **Reference marks:** stick-on X and Y travel scales with pointers, and a ruler on top of the fixed jaw.

Reprint: `vice_body`, `moving_jaw`, `jaw_key` (2), `jaw_face_v`, `jaw_face_plain`. The base, saddle, X table and all other parts are unchanged.

## Builder's decisions

Dovetail angle, gib taper, thread profile, fillets, wall count and infill. Each one is a named parameter in the build123d code.
