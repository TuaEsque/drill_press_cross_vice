# Printed cross vice

A PETG cross vice for a small drill press, modelled in build123d. [`docs/DESIGN.md`](docs/DESIGN.md) gives the reasons for the design.

![Assembly preview](docs/images/preview.png)

## Build

```bash
pip install -r requirements.txt
python build.py --test    # test print only
python build.py           # test print, all parts, collision checks
```

| File | Contents |
|---|---|
| `params.py` | All dimensions and clearances |
| `features.py` | Dovetails, threads and shared shapes |
| `slides.py` | Base, saddle, X table, lead screws, cranks |
| `vice.py` | Vice body, jaws, jaw screw, swivel shoes |
| `test_print.py` | Test parts |
| `build.py` | Assembly, collision checks and export |

## Repository layout

| Folder | Contents |
|---|---|
| `stl/1_test_print/` | Test parts. Print these first. |
| `stl/2_vice_parts/` | All vice parts, ready to print |
| `step/` | Full assembly as STEP (~60 MB) |
| `docs/` | Design notes, renders and photos of the drill press |
| `docs/archive/` | The design before approval, kept for reference |

`build.py` writes new files to `output/`, which git ignores. Copy them to `stl/` and `step/` when you want to publish a change.

The number at the end of each STL name is the quantity to print. Each STL is already in its print position.

## 1. Test print

Print `all_test_parts.stl`. Then check:

| Test | Good result | If it is too tight | If it is too loose |
|---|---|---|---|
| Slide and gib on the rail | Moves by hand. The gib screw can lock it. | Increase `SLIDE_GAP` | Tighten the gib screw first |
| 12 mm screw in the nut | Turns with two fingers | Increase `THREAD_GAP` | Decrease `THREAD_GAP` |
| Gib screw in the slide | Turns with a flat screwdriver | Increase `THREAD_GAP` | Decrease `THREAD_GAP` |

Change clearances by 0.05 mm at a time.

## 2. Print settings (starting point)

- PETG, 0.2 mm layers, 4 walls, 5 top and bottom layers, 25% gyroid infill.
- 100% infill: all screws, nuts, `jaw_key`, `jaw_clip`, `lock_shoe`.
- 6 walls: `vice_body`, `x_table`.
- Use a brim on `x_table`, both gibs and all screws.

| Part | Supports |
|---|---|
| `saddle` | Below the wings only. Keep them off the sloped dovetail sides. |
| `x_table` | In the round recess |
| `vice_body` | Below the overhang around the disc |
| All other parts | None to start. Check the sliced preview. |

## 3. Hardware

- 4 × M8 × 40 mm coach bolts (DIN 603), washers and nuts
- 2 × M6 × 25 mm socket head screws and nuts

## 4. Assembly

1. Press a grip into each crank.
2. Put the four M8 bolts in the base from above. **The saddle covers them later.**
3. Put the Y screw into the base from the rear. Fit the crank and two lock nuts.
4. Put the Y nut into the bottom of the saddle. Slide the saddle on from the rear, then turn the crank to pull it on.
5. Slide in the saddle gib. Fit the three short gib screws.
6. Put the X screw into the X table. Fit the crank and two lock nuts.
7. Put the X nut into the top of the saddle. Slide the X table on from the right, then turn the crank.
8. Slide in the table gib. Fit the three long gib screws.
9. Put the two M6 nuts into their slots. Start the M6 screws.
10. Lower the vice body 3.5 mm forward of centre, then push it back below the rear lip.
11. Turn the vice 45° to each side. Drop one shoe into the pocket that is not covered.
12. Turn the jaw screw into the vice body until the tip shows.
13. Put the moving jaw in place, fully open. Push the two keys through from the rear, below the fixed jaw.
14. Push the screw tip into the jaw. Drop in the jaw clip. Slide both jaw faces in from the top.
15. Fit the knob and the tommy bar.
16. Fit the slot blocks on the bolts, and bolt the vice to the drill table.

## Use

- Drilling only. No milling.
- Always bolt the vice to the table.
- Put scrap wood below the work and set the depth stop. The slide screws are below the vice floor.
- Centre the Y slide before you turn the vice.
- Release the jaws after use. PETG slowly changes shape under load.
