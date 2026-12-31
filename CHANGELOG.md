<!-- esp32-S3-ws4-3d_case v1.1.0 -->
# Changelog

Every file carries the version on its first line. Every change gets an entry, newest first.

Versions are numbered **1.MINOR.PATCH**: fixes raise the last number (1.0.1, 1.0.2 ...),
new features raise the middle one and reset the last (1.1.0, 1.2.0 ...).

## 1.1.0 — 2026-12-31

- **2 mm more room for the battery**: the case is 23.5 mm deep instead of 21.5, which leaves
  8.4 mm between the back wall and the board instead of 6.4. Set by the new `BAT_EXTRA`.
- The standoffs have a wider foot, because the screw heads now sit 5 mm into the back. The
  screws are still M2.5 × 10 mm.
- README: corrected the thickest battery that fits. It said about 7 mm for the old case, but
  the ESP32's shield left only 6.4 mm.
- Only the case body needs reprinting. The button pin and both fit tests are unchanged.

## 1.0.1 — 2026-12-07

- **PRINTING_BAMBU.md**: a guide to printing the case and the button pin on Bambu Lab printers
  in PETG with Bambu Studio - plate, glue, temperatures, process settings, orientation and
  seam, plate order with the fit tests first, grouped by open-frame (A1 mini, A1, A2L),
  enclosed (P1S, P2S, X1 Carbon) and heated-chamber printers (X2D, H2S, H2D, H2C).
- The README links to it. No change to the design or the STL files.

## 1.0.0 — 2026-11-04

The case as released on 2026-10-09 (then called 1.0), renumbered to the 1.MINOR.PATCH
scheme used by the display firmware. No change to the design or the STL files.
