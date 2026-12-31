// esp32-S3-ws4-3d_case v1.1.0
// Wall case for the Waveshare ESP32-S3-Touch-LCD-4 (V4), flush front.
// Same design and parameters as cabby_case.py.
//
// One-piece body. The display goes in from the front and its glass ends up
// flush with the front face, with a ledge just behind the glass edge. Four
// M2.5 screws from the back pull the board's studs onto four standoffs; their
// height (from Waveshare's STEP model) is what makes it flush.
//
// Pick what to render with PART, then F6 and export STL.
// Values marked MEASURE are estimates: check them on your board.

PART = "body";   // "body", "pin", "fit_holes", "fit_front", "assembly"

/* [Board: from Waveshare's STEP model, depths behind the front of the glass] */
GLASS      = 84.2;   // cover glass, square
GLASS_T    = 0.7;    // cover glass thickness (overhangs the LCD by 4.4 mm a side)
STUD_D     = 12.0;   // ends of the threaded studs: the board sits on the standoffs here
PCB_D      = 8.0;    // back face of the PCB
PARTS_D    = 11.1;   // deepest part over the battery
TERM_D     = 15.0;   // terminal block header, the deepest part
TERM_CLR   = 2.5;    // extra room for its plug
HOLE_DX    = 66.5;
HOLE_DY    = 68.5;
HOLE_OFF_X = 0.0;
HOLE_OFF_Y = 0.97;
BTN_TIP_X  = 38.02;  // side-button plunger tips (right-hand edge)
BTN_D      = 10.25;
PWR_Y = 29.05; RST_Y = 21.85; BOOT_Y = 14.65;
LEDGE_IN   = [-38.4, 38.6, -40.6, 40.7];  // ledge opening x0, x1, y0, y1
LEDGE_GAP  = 0.3;
LEDGE_T    = 1.6;

FLUSH = 0.0;     // fine-tune after the first print: + moves the glass out, - in

/* [Wiring] */
CHIN = 16;       // extra height below the glass for the 12 V wires

/* [Battery] */
BAT_W = 34; BAT_H = 52; BAT_T = 5;   // 503450 LiPo (1000 mAh), standing up, leads at the top
BAT_Y = 10;
BAT_GAP = 0.5;
BAT_EXTRA = 2.0;   // extra depth behind the board for the battery: makes the whole case this much deeper

/* [Case] */
CLR       = 0.3;   // gap around the glass
WALL      = 3.0;   // side walls = the frame around the glass
FLOOR     = 4.0;
FACE      = 2.0;   // front face over the chin
FRONT_R   = 1.2;
SCREW_L   = 10;    // M2.5 screws from the back
SCREW_IN  = 3.5;   // thread engagement in the studs
CABLE_D   = 12;  CABLE_Y = -50;
NOTCH_W   = 12;  NOTCH_H = 8;
KEY_X     = 32;  KEY_Y   = 12;
KEY_LIP   = 1.6;
POST_X    = 21;
PIN_D = 3.0; PIN_HEAD = 6.4; PIN_HEAD_T = 1.0;

$fn = 64;

// ---------------------------------------------------------------- derived
INNER   = GLASS + 2 * CLR;
OUTER   = INNER + 2 * WALL;
R_IN    = 0.8;
R_OUT   = R_IN + WALL;
DEPTH   = max(FLOOR + BAT_T + BAT_GAP + PARTS_D, FLOOR + TERM_D + TERM_CLR) + BAT_EXTRA;
GF      = DEPTH + FLUSH;
STAND_Z = GF - STUD_D;
PCB_Z   = GF - PCB_D;
BTN_Z   = GF - BTN_D;
LEDGE_Z = DEPTH - GLASS_T - LEDGE_GAP;
CB_Z    = STAND_Z + SCREW_IN - SCREW_L;
CY      = -CHIN / 2;
IN_H    = INNER + CHIN;
OUT_H   = OUTER + CHIN;
OB      = CY - OUT_H / 2;
IB      = CY - IN_H / 2;
M25_R   = 1.5;
FOOT_R  = 4.6;             // standoff foot: keeps a 1.7 mm wall round the screw-head counterbore
FOOT_Z  = CB_Z + 1.5;
STANDOFFS = [for (sx = [-1, 1], sy = [-1, 1]) [HOLE_OFF_X + sx * HOLE_DX / 2, HOLE_OFF_Y + sy * HOLE_DY / 2]];
assert(CB_Z >= 2.7, "screw too long for the head to sit below the back face");
assert(GF - PARTS_D - (FLOOR + BAT_T) >= BAT_GAP, "battery hits the board");

// ---------------------------------------------------------------- helpers
module rrect(w, h, r) {
    if (r <= 0) square([w, h], center = true);
    else offset(r = r) square([w - 2 * r, h - 2 * r], center = true);
}
module slab(z0, z1) { translate([0, 0, z0]) linear_extrude(z1 - z0) children(); }
module bx(x0, x1, y0, y1, z0, z1) { translate([x0, y0, z0]) cube([x1 - x0, y1 - y0, z1 - z0]); }

module shell() {
    // flat back, rounded front edge
    intersection() {
        hull() {
            slab(0, DEPTH - FRONT_R) translate([0, CY]) rrect(OUTER, OUT_H, R_OUT);
            translate([0, CY, DEPTH - FRONT_R])
                minkowski() {
                    linear_extrude(0.001) rrect(OUTER - 2 * FRONT_R, OUT_H - 2 * FRONT_R, R_OUT - FRONT_R);
                    sphere(r = FRONT_R, $fn = 24);
                }
        }
        slab(0, DEPTH) translate([0, CY]) square([OUTER + 2, OUT_H + 2], center = true);
    }
}

// ---------------------------------------------------------------- body
module ledge() {
    // backstop behind the glass edge, chamfered 45 degrees underneath
    x0 = LEDGE_IN[0]; x1 = LEDGE_IN[1]; y0 = LEDGE_IN[2]; y1 = LEDGE_IN[3];
    lb = LEDGE_Z - LEDGE_T;
    difference() {
        slab(lb - 6, LEDGE_Z) square([INNER + 0.4, INNER], center = true);
        hull() {
            slab(lb, LEDGE_Z + 1) translate([(x0 + x1) / 2, (y0 + y1) / 2]) square([x1 - x0, y1 - y0], center = true);
            slab(lb - 6.01, lb - 6) translate([(x0 + x1) / 2, (y0 + y1) / 2]) square([x1 - x0 + 12, y1 - y0 + 12], center = true);
        }
    }
}

module body() {
    difference() {
        union() {
            difference() {
                shell();
                slab(FLOOR, DEPTH - FACE) translate([0, CY]) rrect(INNER, IN_H, R_IN);
                slab(FLOOR, DEPTH + 1) rrect(INNER, INNER, R_IN);   // glass opening
            }
            ledge();
            for (p = STANDOFFS) translate([p[0], p[1], 0]) {
                cylinder(r = 3.6, h = STAND_Z);
                cylinder(r = FOOT_R, h = FOOT_Z);
            }
            slab(0, FLOOR + 2) translate([0, BAT_Y]) difference() {      // battery pocket (low: the terminal block passes over it)
                rrect(BAT_W + 3.0, BAT_H + 3.0, 1.5);
                rrect(BAT_W + 1.0, BAT_H + 1.0, 1.0);
                translate([0, BAT_H / 2 + 1]) square([20, 6], center = true);   // gap for the leads
            }
            difference() {                                               // zip-tie anchor
                bx(10, 18, CABLE_Y - 5, CABLE_Y + 5, 0, FLOOR + 6);
                bx(11.75, 16.25, CABLE_Y - 6, CABLE_Y + 6, FLOOR + 1.2, FLOOR + 3.8);
            }
            for (sx = [-1, 1])                                           // print posts under the bottom ledge
                bx(sx * POST_X - 1.5, sx * POST_X + 1.5, -INNER / 2 - 3, -INNER / 2 + 0.5, 0, DEPTH - 1);
        }
        // M2.5 from the back, counterbored
        for (p = STANDOFFS) translate([p[0], p[1], -1]) {
            cylinder(r = M25_R, h = STAND_Z + 2);
            cylinder(r = 2.9, h = CB_Z + 1);
        }
        translate([0, CABLE_Y, -1]) cylinder(d = CABLE_D, h = FLOOR + 11);     // cable hole
        bx(-NOTCH_W / 2, NOTCH_W / 2, OB - 1, IB + 0.5, -1, NOTCH_H);          // surface-wiring notch
        // keyholes: head in through the big hole, then slide down
        for (sx = [-1, 1]) translate([sx * KEY_X, KEY_Y, 0]) {
            translate([0, 0, -1]) cylinder(r = 4.3, h = FLOOR + 2);
            slab(-1, FLOOR + 1) translate([0, 5]) rrect(4.3, 14.3, 2.15);
            slab(KEY_LIP, FLOOR + 1) translate([0, 5]) rrect(8.6, 18.6, 4.3);
        }
        // vents behind the PCB: in at the bottom, out at the top
        for (xv = [-27, -21, -15, 15, 21, 27])
            bx(xv - 1, xv + 1, INNER / 2 - 0.5, OUTER / 2 + 1, FLOOR + 3, PCB_Z - 2);
        for (xv = [-17, -11, 11, 17])
            bx(xv - 1, xv + 1, OB - 1, IB + 0.5, FLOOR + 3, PCB_Z - 2);
        // right-hand wall: power-button pin with a recess for its head, RESET paper-clip hole
        translate([INNER / 2 - 0.5, 0, BTN_Z]) rotate([0, 90, 0]) {
            translate([0, PWR_Y]) cylinder(r = PIN_D / 2 + 0.2, h = WALL + 1.5);
            translate([0, RST_Y]) cylinder(r = 1.1, h = WALL + 1.5);
        }
        translate([OUTER / 2 - PIN_HEAD_T - 0.1, PWR_Y, BTN_Z]) rotate([0, 90, 0]) cylinder(r = PIN_HEAD / 2 + 0.3, h = 5);
    }
}

module pin() {
    shaft = (OUTER / 2 - PIN_HEAD_T - 0.1) - (BTN_TIP_X + 0.3);
    cylinder(r = PIN_HEAD / 2, h = PIN_HEAD_T);
    cylinder(r = PIN_D / 2, h = PIN_HEAD_T + shaft);
}

// ---------------------------------------------------------------- fit tests
module fit_holes() {
    W = INNER - 0.5;
    difference() {
        union() {
            slab(0, 1.2) difference() {
                rrect(W, W, R_IN);
                rrect(W - 16, W - 16, 2);
            }
            for (p = STANDOFFS) translate([p[0], p[1], 0]) cylinder(r = 4, h = 1.2);
            slab(0, 2.2) translate([0, W / 2 - 10]) rrect(6, 3, 0.5);        // "up" marker
            slab(0, 2.2) translate([W / 2 - 4, PWR_Y]) rrect(8, 1.2, 0.3);   // PWRKEY height
        }
        for (p = STANDOFFS) translate([p[0], p[1], -1]) cylinder(r = M25_R, h = 3);
    }
}

module fit_front() {
    translate([0, 0, -(DEPTH - 6)]) intersection() {
        body();
        slab(DEPTH - 6, DEPTH + 1) translate([0, CY]) square([OUTER + 2, OUT_H + 2], center = true);
    }
}

// ---------------------------------------------------------------- output
// Print orientation: everything as modelled (body back on the bed, pin on its head).

if (PART == "body")      body();
if (PART == "fit_holes") fit_holes();
if (PART == "fit_front") fit_front();
if (PART == "pin")       pin();
if (PART == "assembly") {
    color("SteelBlue") body();
    color("Black") translate([0, 0, GF - GLASS_T]) linear_extrude(GLASS_T) square(GLASS, center = true);
    color("DimGray") translate([0, 1.05, GF - 3.2]) linear_extrude(2.4) square([75.4, 76.9], center = true);
    color("SeaGreen") translate([0, 0.97, PCB_Z]) linear_extrude(1.6) square([74.5, 76.5], center = true);
}
