<!-- esp32-S3-ws4-3d_case v1.0.1 -->
# Printing the case on a Bambu Lab printer

How to print the case and the button pin in **PETG with Bambu Studio** (OrcaSlicer works the
same way). The settings are grouped by **type of printer** rather than by model, because
Bambu's line-up changes often: find your printer in the first table and use that column.

The case is **90.8 × 106.8 × 21.5 mm**, so it fits on every Bambu Lab bed, the A1 mini's
180 mm one included. No supports are needed.

## 1. Which group is your printer in?

| Group | Printers | What it means for PETG |
|---|---|---|
| **A: open frame** | A1 mini, A1, A2L (and the older P1P) | Fine for PETG. Keep the printer out of draughts: a cold room weakens the bond between layers. |
| **B: enclosed, no chamber heater** | P1S, P2S (and the older X1 Carbon, X1E) | The best match for PETG. Keep the door and lid closed at 70 °C bed. |
| **C: heated chamber** | X2D, H2S, H2D, H2C | Leave the chamber heater **off**: PETG doesn't need it, and a hot chamber can soften the filament before it reaches the nozzle. Door closed. |

A newer model not listed: open frame → A, enclosed → B, enclosed with a chamber heater → C.

## 2. Filament and plate

| | Setting |
|---|---|
| Filament | **Bambu PETG Basic** or **PETG HF** with their own Bambu Studio profiles. Other brands (add:north, Prusament, ...): **Generic PETG**, with the nozzle temperature from the spool label. |
| Nozzle | Keep the profile's value. Bambu's range for PETG is 240–270 °C; for another brand, start in the middle of what its label says. |
| Plate | **Textured PEI** (comes with most Bambu printers). The **Smooth PEI / High-Temperature** plate works too. Not the **Cool Plate**. |
| Bed | **70 °C** on either PEI plate (Bambu's range for PETG is 60–80 °C). |
| Glue | **A thin layer of glue stick**, even on textured PEI. The case has a large flat back, and PETG can bond to PEI so hard that it pulls the coating off when you remove it. Here the glue is a release layer, not for grip. **On smooth PEI, glue is a must.** |
| Drying | PETG takes up moisture, which gives stringing and a rough front face. If the spool has been open for a while, dry it first: Bambu recommends 70 °C for 8 h (or use the AMS's drying function, if yours has one). |

In Bambu Studio, choose the plate in the printer section on the left (**Plate type**) so the
bed temperature follows it.

## 3. Settings for the case

Start from the process preset **0.20mm Standard @BBL** (the name ends with your printer, e.g.
"@BBL A1M") and change:

| Tab → setting | Value | Why |
|---|---|---|
| Strength → Wall loops | **3** | Firm walls round the screws and the keyholes |
| Strength → Sparse infill density | **20 %** | |
| Strength → Sparse infill pattern | **Gyroid** | Even strength, quiet to print |
| Quality → Ironing → Ironing type | **Top surfaces** | The front face is the last layer: ironing makes the frame round the glass smooth |
| Quality → Seam position | **Back** | Puts the seam on the case's top edge (see below), where nobody looks |
| Support → Enable support | **Off** | The ledge has a 45° chamfer, and the chin bridges onto two posts |
| Others → Brim type | **Auto** (or No brim) | Not needed with glue on PEI. On an A-group printer in a cool room, a mouse-ear brim does no harm |

Everything else stays at the preset values, speeds included.

**Orientation:** import `stl/cabby_case_body.stl` and leave it as it is, with the back on the
plate. The top of the case (the end with the two keyholes) then points to the back of the
printer, which is where "Seam position: Back" puts the seam.

If Bambu Studio warns about **floating regions** or **overhangs** without supports, continue: it
means the bridge over the chin, which prints fine.

## 4. The button pin and the fit tests

Bambu Studio projects can have several plates, each with its own settings. A good order:

| Plate | Parts | Process preset |
|---|---|---|
| 1 | `stl/fit_test_front.stl` and `stl/fit_test_holes.stl` | 0.20mm Standard, settings as above |
| 2 | `stl/cabby_case_body.stl` | 0.20mm Standard, settings as above |
| 3 | `stl/button_pin.stl` (as it is, standing on its head) | **0.12mm Fine @BBL**, no ironing |

**Print plate 1 first** and check the fit as the README describes: the display should drop into
the front test with an even, hair-thin gap round the glass, and the holes in the frame should
line up with the board's studs. If the glass sits a few tenths proud or deep, change `FLUSH` in
`cabby_case.scad` and export a new body, rather than scaling the STL in the slicer.

The pin is tiny (0.1 cm³). If it doesn't stick on its own, print two or three at once and add a
brim; they are useful as spares anyway.

## 5. After printing

- Let the plate cool before taking the case off; flex the plate and it comes free. Wash the glue
  off the plate with warm water and a drop of washing-up liquid now and then.
- Remove any strings inside the screw holes with the M2.5 screws themselves: turn each one in
  once before fitting the display.
- Check that the button pin slides freely in its hole. If it is tight, turn a 3 mm drill through
  the hole by hand.

## Quick reference

| | A: open frame | B: enclosed | C: heated chamber |
|---|---|---|---|
| Plate | Textured PEI + thin glue | Textured PEI + thin glue | Textured PEI + thin glue |
| Bed | 70 °C | 70 °C | 70 °C |
| Nozzle | profile (240–270 °C) | profile | profile |
| Door / lid | — | closed | closed, chamber heater off |
| Layers | 0.20 mm (pin 0.12) | 0.20 mm (pin 0.12) | 0.20 mm (pin 0.12) |
| Walls / infill | 3 / 20 % gyroid | 3 / 20 % gyroid | 3 / 20 % gyroid |
| Ironing | top surfaces | top surfaces | top surfaces |
| Supports | off | off | off |

The temperature ranges, plate choice and drying come from the
[Bambu Lab filament guide](https://wiki.bambulab.com/en/general/filament-guide-material-table)
and the [Bambu Lab glue guide](https://wiki.bambulab.com/en/general/how-to-use-bbl-liquid-glue).
The rest are this case's own settings, the same as in the README's printing section.
