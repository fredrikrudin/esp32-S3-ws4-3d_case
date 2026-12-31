<!-- esp32-S3-ws4-3d_case v1.1.0 -->
# esp32-S3-ws4-3d_case

**Version 1.1.0** - what changed in each version is in [CHANGELOG.md](CHANGELOG.md).

A 3D-printed wall case for the **Waveshare ESP32-S3-Touch-LCD-4 (V4)**, the
480×480 touch display used by [esp32-S3-ws4-caravan](https://github.com/fredrikrudin/esp32-S3-ws4-caravan)
and [esp32-S3-ws4-boat](https://github.com/fredrikrudin/esp32-S3-ws4-boat).

[![CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg)](LICENSE.md) Free for non-commercial use - see [License](#license). Designed with the help of Claude (Anthropic's AI).

One printed part, hung on the wall on two screws. The display goes in from the front and its
glass sits **flush with the front face**, with a 0.3 mm gap all round and a 3 mm frame.
Below the screen, a 16 mm chin takes the 12 V cable out of the wall and up into the board's
terminal plug. There is a pocket for a 1000 mAh LiPo behind the board, the power button
works through a printed pin, and RESET through a paper-clip hole.

Outside: **90.8 wide × 106.8 tall × 23.5 mm deep.** Prints in PETG without supports.

![Exploded view](preview/exploded.png)

| | |
|---|---|
| ![The case](preview/body.png) | ![Section through the centre](preview/section_centre.png) |
| ![Section through a standoff](preview/section_standoffs.png) | ![Section through the power button](preview/section_power_button.png) |

> **Status:** the measurements come from Waveshare's 3D model, and `tools/fitcheck.py`
> checks the fit against it. Print the two fit tests first, and adjust `FLUSH` if the glass
> sits a few tenths proud or deep.

## Files

| File | What it is |
|---|---|
| `stl/cabby_case_body.stl` | The case |
| `stl/button_pin.stl` | The pin that presses the power button |
| `stl/fit_test_front.stl`, `stl/fit_test_holes.stl` | Quick test prints: the front 6 mm with the ledge, and the four screw holes |
| `cabby_case.scad` | The design in OpenSCAD: change the numbers, pick a `PART`, render and export |
| `cabby_case.py` | The same design in Python (numpy + scikit-image), which made the STL files |
| `preview.py`, `exploded.py` | Redraw the pictures in `preview/` (needs matplotlib) |
| `check.py` | Checks each STL: size, position on the bed, volume, closed solid (`python3 check.py stl`) |
| `tools/fitcheck.py`, `tools/board_parts.npz` | Fit check against the board's parts, taken from Waveshare's 3D model |
| `PRINTING_BAMBU.md` | How to print it on a Bambu Lab printer, with Bambu Studio settings |
| `CHANGELOG.md` | What changed in each version |

## Dimensions from Waveshare's 3D model

All the board measurements come from `esp32-s3-touch-lcd-4_asm.stp`. The table gives
depths behind the front of the glass:

| | Value |
|---|---|
| Cover glass | 84.2 × 84.2, **0.7 mm thick**, overhanging the LCD by 4.4 mm a side |
| LCD module behind it | 75.4 × 76.9 |
| Back face of the circuit board | 8.0 |
| Ends of the four threaded studs | **12.0**: the board sits on the standoffs here |
| Deepest parts | 11.1 over the battery, 15.0 at the terminal block |
| Stud spacing | 66.5 × 68.5, centred left to right and 0.97 mm above the glass centre |
| Side buttons (right edge) | PWR 29.05, RESET 21.85, BOOT 14.65 mm above the glass centre; plunger tips 38.0 from the centre, 10.25 deep |

`tools/fitcheck.py tools/board_parts.npz` checks the case against the model. With the board in place nothing
touches except the studs on the standoffs, and nothing catches on the way in from
the front.

## How the flush front works

- Four M2.5 screws come in from the back of the case into the board's threaded studs and
  pull them onto four standoffs. **The standoff height sets the flush fit**, and it
  comes straight from the 3D model.
- A narrow **ledge** sits 0.3 mm behind the edge of the glass. The thin glass overhangs
  the LCD, so the ledge stops the edge being pushed in. It doesn't carry the board, so
  tightening the screws can't press on the glass.
- If your print comes out a few tenths off, set `FLUSH` to the difference and reprint
  (`+` moves the glass out, `-` in).

## Battery

The pocket fits a **503450 LiPo (1000 mAh, 34 × 52 × 5.0 mm, PH2.0 plug)** standing
upright, with its leads at the top next to the board's BAT socket. The
pocket frame has a gap there for the wires.

**Check the polarity before you plug it in.** The PH2.0 plugs on these cells aren't
wired the same way by every seller, and a reversed battery can damage the charger.
Compare red/black with the + and − marks by the board's BAT socket. If they're the
wrong way round, swap the two pins in the plug (lift the tab with a needle).

There is **8.4 mm** between the back wall and the deepest part over the battery (the ESP32's
metal shield). Leave at least 0.5 mm free, so use a cell up to about 7.9 mm thick, and less
if it has swollen or has thick tape on it.

The depth comes from the terminal block, with 2.5 mm behind it for the plug (`TERM_CLR`,
the plug isn't in Waveshare's model), plus `BAT_EXTRA` = 2 mm for the battery. Change
`BAT_EXTRA` to make the case deeper or shallower; 0 gives the 21.5 mm case from version 1.0.

**Print the two fit tests before the case itself**:

- `stl/fit_test_front.stl`: the front 6 mm of the case, including the ledge. The display
  should drop in with an even, hair-thin gap round the glass.
- `stl/fit_test_holes.stl`: a thin frame with the four holes. Lay it on the back of the
  board and check the holes line up with the studs.

## Printing (CR-200B, PrusaSlicer, PETG)

On a **Bambu Lab** printer, follow [PRINTING_BAMBU.md](PRINTING_BAMBU.md) instead: settings for
Bambu Studio, grouped by open-frame, enclosed and heated-chamber printers.

| Part | Orientation | Volume |
|---|---|---|
| `stl/cabby_case_body.stl` | as is, back on the bed | 66.1 cm³ |
| `stl/button_pin.stl` | as is, standing on its head | 0.1 cm³ |

No supports needed:
- The ledge has a 45° chamfer underneath.
- The front face over the chin bridges onto the bottom wall and two small posts.
- The side holes are small.

Use 0.2 mm layers, 3 perimeters and 20 % gyroid infill. The front face is the
last layer, so turn on ironing to give a smooth finish around the glass. Print the pin
at 0.1 mm layers.

## Hardware

- **4 × M2.5 × 10 mm cap screws** from the back. That gives 3.5 mm of thread in the
  studs, and the heads sit in counterbores. Don't go longer: the studs are open at the front,
  and a longer screw would push on the back of the LCD.
- **2 × wall screws**, 3.5–4 mm shank, with heads 7–8 mm across and at most 2.2 mm tall,
  **64 mm apart horizontally** and 12 mm above the centre of the screen. Leave the
  underside of each head about 1.8 mm out from the wall.
- One cable tie, at most 4.5 mm wide.

## Assembly

1. Drill the wall hole for the 12 V cable 50 mm below where the centre of the
   screen will be. Wires run along the wall come in through the notch at the
   bottom instead.
2. Feed the cable through the hole in the chin and tie it to the anchor.
3. Put the LiPo in its pocket, leads at the top.
4. Screw the wires into the terminal plug and push it onto the board, then plug in
   the battery.
5. Lower the display in from the front, buttons to the right. The terminal plug goes
   down past the ledge.
6. Hold the glass and turn the case over. Fit the four M2.5 screws from the back.
7. Push the button pin in from the outside, through the hole on the right.
8. Hang it: heads into the round holes, then slide down.

To get the display out, lift the case off the wall and undo the four screws. Then push
the board out from behind through the screw holes with a 2 mm hex key.

## Buttons

- **Power:** the printed pin goes through the right-hand wall and rests against the
  button, with its head flush in a recess. Press the head.
- **RESET:** a 2.2 mm hole for a paper clip, just below the power pin.
- **BOOT:** stays covered, because it's only needed for flashing.

## Editing

`cabby_case.scad` is the file to edit. Open it in OpenSCAD, change the numbers, set
`PART` to `body`, `pin`, `fit_holes`, `fit_front` or `assembly`, then render (F6)
and export the STL.

`cabby_case.py` builds the same parts using only numpy and scikit-image:
`RES=0.25 python3 cabby_case.py stl`. `preview.py` and `exploded.py` redraw the
pictures, and `tools/fitcheck.py tools/board_parts.npz` runs the fit check.

## Not included

- **No USB-C or SD card slot**, as chosen earlier. USB-C is on the right-hand edge,
  10.7 mm below the centre, and 9 mm deep, if you want one later.

## License

Copyright (c) 2026 Fredrik Rudin. Licensed under
[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/):
you may print, share and change it for non-commercial purposes, with credit to the author.
Selling the design, the files or printed cases needs the author's permission. Details are in
[LICENSE.md](LICENSE.md).

The case was designed with the help of **Claude**, an AI model by
[Anthropic](https://www.anthropic.com), under the author's direction.

The display and its 3D model are Waveshare's; this project is not made by or affiliated
with Waveshare.
