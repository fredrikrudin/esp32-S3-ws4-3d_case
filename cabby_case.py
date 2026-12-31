# esp32-S3-ws4-3d_case v1.1.0
"""Wall case for the Waveshare ESP32-S3-Touch-LCD-4 (V4), flush front.

One-piece body. The display goes in from the front through a square opening
and its glass ends up flush with the front face, with a 0.3 mm gap all round.
Four M2.5 screws from the back of the body pull it onto four standoffs, and
the standoff height is what makes it flush. The body hangs on two wall screws
(keyholes) and holds the LiPo; the 12 V cable comes in through the chin
under the screen and turns up into the terminal block.

Coordinates: mm, z = 0 at the wall, +z towards the viewer, +y up.
Built from signed distance functions and meshed with marching cubes, so it
only needs numpy and scikit-image.

Values marked MEASURE are estimates: check them on your board before printing.
"""
import numpy as np
from skimage import measure
import struct, sys, os

# ------------------------------------------------------------------ parameters
# Board dimensions from Waveshare's STEP model (esp32-s3-touch-lcd-4_asm.stp),
# in front-view coordinates: x right, y up, centred on the glass. Depths are
# measured backwards from the front of the glass.
GLASS        = 84.2   # cover glass, square
GLASS_T      = 0.7    # cover glass thickness; it overhangs the LCD by 4.4 mm a side
STUD_D       = 12.0   # ends of the four threaded studs: the board sits on the standoffs here
PCB_D        = 8.0    # back face of the PCB
PARTS_D      = 11.1   # deepest part over the battery (ESP32 module shield)
TERM_D       = 15.0   # deepest part anywhere (terminal block header)
TERM_CLR     = 2.5    # extra room behind it for the plug, which isn't in the model
HOLE_DX      = 66.5   # stud spacing, left to right
HOLE_DY      = 68.5   # stud spacing, top to bottom
HOLE_OFF_X   = 0.0    # stud pattern centre vs glass centre
HOLE_OFF_Y   = 0.97
# side buttons on the right-hand edge, pushed towards the board
BTN_TIP_X    = 38.02  # plunger tip
BTN_D        = 10.25  # plunger centre depth
PWR_Y, RST_Y, BOOT_Y = 29.05, 21.85, 14.65
# everything behind the glass must pass through the ledge when the display goes in
LEDGE_IN     = (-38.4, 38.6, -40.6, 40.7)   # ledge opening: x0, x1, y0, y1 (LCD, buttons, FPC, terminal plug)
LEDGE_GAP    = 0.3    # glass back to ledge (the standoffs carry the board, the ledge is a backstop)
LEDGE_T      = 1.6

FLUSH        = 0.0    # fine-tune after the first print: + moves the glass out, - in

CHIN         = 16.0   # extra height below the glass: the 12 V wires turn up into the terminal plug here

BAT_W, BAT_H, BAT_T = 34.0, 52.0, 5.0    # 503450 LiPo (1000 mAh), standing up, leads at the top
BAT_Y        = 10.0                       # pocket centre (y): leads end up next to the BAT socket, clear of the terminal block
BAT_GAP      = 0.5                        # between the battery and the deepest part in front of it
BAT_EXTRA    = 2.0                        # extra depth behind the board for the battery: makes the whole case this much deeper

CLR          = 0.3    # gap around the glass (visible from the front)
WALL         = 3.0    # side walls = the frame you see around the glass
FLOOR        = 4.0    # back (keyholes live in it)
FACE         = 2.0    # thickness of the front face over the chin
FRONT_R      = 1.2    # rounding of the outer front edge

SCREW_L      = 10.0   # M2.5 screws from the back into the studs
SCREW_IN     = 3.5    # thread engagement in the studs (they are 4 mm deep and open at the front)

CABLE_D      = 12.0   # cable hole through the back, in the chin
CABLE_Y      = -50.0
NOTCH_W      = 12.0   # cable notch in the bottom edge, for wires run on the surface
NOTCH_H      = 8.0
KEY_X        = 32.0   # keyholes at x = +-KEY_X, y = KEY_Y (above the centre of mass)
KEY_Y        = 12.0
KEY_LIP      = 1.6    # plastic between the wall and the screw head
POST_X       = 21.0   # two posts in the chin hold up the bottom ledge while printing

PIN_D        = 3.0    # power-button pin
PIN_HEAD     = 6.4
PIN_HEAD_T   = 1.0

RES = float(os.environ.get("RES", "0.2"))   # mesh resolution, mm

# ------------------------------------------------------------------ derived
INNER   = GLASS + 2 * CLR
OUTER   = INNER + 2 * WALL
R_IN    = 0.8
R_OUT   = R_IN + WALL
DEPTH   = max(FLOOR + BAT_T + BAT_GAP + PARTS_D, FLOOR + TERM_D + TERM_CLR) + BAT_EXTRA   # back of the case to the front face
GF      = DEPTH + FLUSH                       # front of the glass (z)
STAND_Z = GF - STUD_D                         # standoff tops
PCB_Z   = GF - PCB_D
BTN_Z   = GF - BTN_D
LEDGE_Z = DEPTH - GLASS_T - LEDGE_GAP         # front face of the ledge
CB_Z    = STAND_Z + SCREW_IN - SCREW_L        # where the screw heads seat
CY      = -CHIN / 2                           # centre of the outline (the glass is at y = 0)
IN_H    = INNER + CHIN
OUT_H   = OUTER + CHIN
OB      = CY - OUT_H / 2                      # bottom outside
IB      = CY - IN_H / 2                       # bottom inside
M25_R   = 1.5
FOOT_R  = 4.6                                 # standoff foot: keeps a 1.7 mm wall round the screw-head counterbore
FOOT_Z  = CB_Z + 1.5
STANDOFFS = [(HOLE_OFF_X + sx * HOLE_DX / 2, HOLE_OFF_Y + sy * HOLE_DY / 2) for sx in (-1, 1) for sy in (-1, 1)]
assert CB_Z >= 2.7, "screw too long for the head to sit below the back face"
assert GF - PARTS_D - (FLOOR + BAT_T) >= BAT_GAP, "battery hits the board"

# ------------------------------------------------------------------ SDF helpers
def rrect2(x, y, w, h, r, cx=0.0, cy=0.0):
    qx = np.abs(x - cx) - (w / 2 - r)
    qy = np.abs(y - cy) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def circle2(x, y, r, cx=0.0, cy=0.0):
    return np.hypot(x - cx, y - cy) - r

def extrude(d2, z, z0, z1):
    dz = np.maximum(z0 - z, z - z1)
    return np.minimum(np.maximum(d2, dz), 0) + np.hypot(np.maximum(d2, 0), np.maximum(dz, 0))

def box(x, y, z, x0, x1, y0, y1, z0, z1):
    return extrude(rrect2(x, y, x1 - x0, y1 - y0, 0, (x0 + x1) / 2, (y0 + y1) / 2), z, z0, z1)

U = np.minimum
def D(a, b): return np.maximum(a, -b)

# ------------------------------------------------------------------ parts
def shell(x, y, z):
    """Outer block with a rounded front edge and a flat back."""
    d2 = rrect2(x, y, OUTER - 2 * FRONT_R, OUT_H - 2 * FRONT_R, R_OUT - FRONT_R, 0, CY)
    dz = z - (DEPTH - FRONT_R)
    front = np.hypot(np.maximum(d2, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(d2, dz), 0) - FRONT_R
    s = np.maximum(front, -z)
    return np.maximum(s, extrude(rrect2(x, y, OUTER, OUT_H, R_OUT, 0, CY), z, 0, DEPTH + 1))

def body(x, y, z):
    s = shell(x, y, z)
    # inside: the whole cavity behind the front face, plus the glass opening through it
    s = D(s, extrude(rrect2(x, y, INNER, IN_H, R_IN, 0, CY), z, FLOOR, DEPTH - FACE))
    s = D(s, extrude(rrect2(x, y, INNER, INNER, R_IN), z, FLOOR, DEPTH + 1))

    # ---- ledge behind the glass edge, with a 45 degree chamfer under it so it prints without supports
    x0, x1, y0, y1 = LEDGE_IN
    lw, lh, lx, ly = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    lb = LEDGE_Z - LEDGE_T                                    # underside of the ledge
    grow = np.maximum(lb - z, 0)                              # the opening widens 1:1 below it
    opening = rrect2(x, y, lw + 2 * grow, lh + 2 * grow, 0.6, lx, ly)
    inside = rrect2(x, y, INNER + 0.4, INNER, R_IN)           # stays within the glass square (+ into the side walls)
    ledge = np.maximum(np.maximum(-opening, inside), np.maximum(z - LEDGE_Z, (lb - 6.0) - z))
    s = U(s, ledge)

    # ---- added inside
    for (cx, cy) in STANDOFFS:                                     # standoffs: set the flush depth
        s = U(s, extrude(circle2(x, y, 3.6, cx, cy), z, 0, STAND_Z))
        s = U(s, extrude(circle2(x, y, FOOT_R, cx, cy), z, 0, FOOT_Z))
    frame = D(rrect2(x, y, BAT_W + 3.0, BAT_H + 3.0, 1.5, 0, BAT_Y), rrect2(x, y, BAT_W + 1.0, BAT_H + 1.0, 1.0, 0, BAT_Y))
    frame = D(frame, rrect2(x, y, 20.0, 6.0, 0.5, 0, BAT_Y + BAT_H / 2 + 1.0))   # gap at the top for the leads
    s = U(s, extrude(frame, z, 0, FLOOR + 2.0))                    # battery pocket (low: the terminal block passes over it)
    tie = box(x, y, z, 10, 18, CABLE_Y - 5, CABLE_Y + 5, 0, FLOOR + 6)
    tie = D(tie, box(x, y, z, 11.75, 16.25, CABLE_Y - 6, CABLE_Y + 6, FLOOR + 1.2, FLOOR + 3.8))
    s = U(s, tie)                                                  # zip-tie anchor
    for sx in (-1, 1):                                             # print posts under the bottom ledge
        s = U(s, box(x, y, z, sx * POST_X - 1.5, sx * POST_X + 1.5, -INNER / 2 - 3.0, -INNER / 2 + 0.5, 0, DEPTH - 1))

    # ---- cuts
    for (cx, cy) in STANDOFFS:                                     # M2.5 from the back, counterbored
        s = D(s, extrude(circle2(x, y, M25_R, cx, cy), z, -1, STAND_Z + 1))
        s = D(s, extrude(circle2(x, y, 2.9, cx, cy), z, -1, CB_Z))
    s = D(s, extrude(circle2(x, y, CABLE_D / 2, 0, CABLE_Y), z, -1, FLOOR + 10))   # cable hole
    s = D(s, box(x, y, z, -NOTCH_W / 2, NOTCH_W / 2, OB - 1, IB + 0.5, -1, NOTCH_H))  # surface-wiring notch
    for sx in (-1, 1):                                             # keyholes
        kx = sx * KEY_X
        s = D(s, extrude(circle2(x, y, 4.3, kx, KEY_Y), z, -1, FLOOR + 1))
        s = D(s, extrude(rrect2(x, y, 4.3, 14.3, 2.15, kx, KEY_Y + 5.0), z, -1, FLOOR + 1))
        s = D(s, extrude(rrect2(x, y, 8.6, 18.6, 4.3, kx, KEY_Y + 5.0), z, KEY_LIP, FLOOR + 1))
    # vents behind the PCB: in at the bottom, out at the top
    for xv, side in [(v, 1) for v in (-27, -21, -15, 15, 21, 27)] + [(v, -1) for v in (-17, -11, 11, 17)]:
        y0_, y1_ = (INNER / 2 - 0.5, OUTER / 2 + 1) if side > 0 else (OB - 1, IB + 0.5)
        s = D(s, box(x, y, z, xv - 1.0, xv + 1.0, y0_, y1_, FLOOR + 3, PCB_Z - 2))
    # right-hand wall: a pin for the power button, a paper-clip hole for RESET
    xa, xb = INNER / 2 - 0.5, OUTER / 2 + 1
    side = np.maximum(xa - x, x - xb)
    s = D(s, np.maximum(np.hypot(y - PWR_Y, z - BTN_Z) - (PIN_D / 2 + 0.2), side))
    s = D(s, np.maximum(np.hypot(y - PWR_Y, z - BTN_Z) - (PIN_HEAD / 2 + 0.3), np.maximum(OUTER / 2 - PIN_HEAD_T - 0.1 - x, x - xb)))
    s = D(s, np.maximum(np.hypot(y - RST_Y, z - BTN_Z) - 1.1, side))
    return s

def pin(x, y, z):
    """Power-button pin, printed standing on its head. It goes in from the
    outside and rests against the button; the head sits flush in the wall."""
    shaft = (OUTER / 2 - PIN_HEAD_T - 0.1) - (BTN_TIP_X + 0.3)
    s = extrude(circle2(x, y, PIN_HEAD / 2), z, 0, PIN_HEAD_T)
    s = U(s, extrude(circle2(x, y, PIN_D / 2), z, 0, PIN_HEAD_T + shaft))
    return s

def fit_holes(x, y, z):
    """1.2 mm plate with the four M2.5 holes: lay it on the back of the board
    and check the holes line up before printing the body."""
    W = INNER - 0.5
    s = extrude(rrect2(x, y, W, W, R_IN), z, 0, 1.2)
    s = D(s, extrude(rrect2(x, y, W - 16, W - 16, 2), z, -1, 2))      # save plastic
    s = U(s, extrude(rrect2(x, y, 8, 1.2, 0.3, W / 2 - 4, PWR_Y), z, 0, 2.2))   # PWRKEY height mark
    for (cx, cy) in STANDOFFS:
        s = U(s, extrude(circle2(x, y, 4.0, cx, cy), z, 0, 1.2))
        s = D(s, extrude(circle2(x, y, M25_R, cx, cy), z, -1, 2))
    s = U(s, extrude(rrect2(x, y, 6, 3, 0.5, 0, W / 2 - 10), z, 0, 2.2))   # "up" marker
    return s

def fit_front(x, y, z):
    """The front 6 mm of the body: the glass should drop into the opening with
    an even hair of a gap, and the board through the ledge."""
    return np.maximum(body(x, y, z), DEPTH - 6.0 - z)

# ------------------------------------------------------------------ meshing
def mesh(fn, xr, yr, zr, res):
    # The grid is shifted by an odd fraction of a step so that no flat face of
    # the model lands exactly on grid points, which would leave holes in the mesh.
    sh = 0.3719 * res
    xs = np.arange(xr[0] + sh, xr[1] + res, res)
    ys = np.arange(yr[0] + sh * 1.31, yr[1] + res, res)
    zs = np.arange(zr[0] + sh * 0.77, zr[1] + res, res)
    vol = np.empty((len(xs), len(ys), len(zs)), dtype=np.float32)
    Y, Z = np.meshgrid(ys, zs, indexing="ij")
    for i, xv in enumerate(xs):             # slice by slice keeps memory down
        vol[i] = fn(np.full_like(Y, xv), Y, Z)
    vol[0], vol[-1], vol[:, 0], vol[:, -1], vol[:, :, 0], vol[:, :, -1] = 1, 1, 1, 1, 1, 1
    # A grid point lying (almost) exactly on the surface makes several mesh
    # vertices land on the same spot and pinches the mesh. Nudge those points
    # 0.001 mm outwards; nothing printable changes.
    vol[np.abs(vol) < 1e-3] = 1e-3
    v, f, _, _ = measure.marching_cubes(vol, 0.0, spacing=(res, res, res))
    v += np.array([xs[0], ys[0], zs[0]])
    # weld duplicate vertices and drop zero-area triangles
    q = np.round(v / 1e-5).astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    v = v[first]
    f = inv.reshape(-1)[f]
    keep = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])
    f = f[keep]
    return v, f

def write_stl(path, v, f):
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    data = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    data["n"], data["v"] = n, tri
    with open(path, "wb") as fh:
        fh.write(b"Cabby case".ljust(80, b" "))
        fh.write(struct.pack("<I", len(f)))
        data.tofile(fh)

def build(outdir, res=RES):
    os.makedirs(outdir, exist_ok=True)
    m = OUTER / 2 + 2
    ym = (OB - 2, OUTER / 2 + 2)
    # body: printed as is, back on the bed
    v, f = mesh(body, (-m, m), ym, (-1, DEPTH + 1), res)
    write_stl(os.path.join(outdir, "cabby_case_body.stl"), v, f)
    v, f = mesh(fit_holes, (-m, m), (-m, m), (-1, 3.2), res)
    write_stl(os.path.join(outdir, "fit_test_holes.stl"), v, f)
    # front ring: printed the same way up as the body
    v, f = mesh(fit_front, (-m, m), ym, (DEPTH - 7, DEPTH + 1), res)
    v[:, 2] -= DEPTH - 6.0
    write_stl(os.path.join(outdir, "fit_test_front.stl"), v, f)
    v, f = mesh(pin, (-5, 5), (-5, 5), (-1, 12), min(res, 0.1))
    write_stl(os.path.join(outdir, "button_pin.stl"), v, f)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    build(out)
    print(f"outside {OUTER:.1f} x {OUT_H:.1f} x {DEPTH:.1f} mm, glass opening {INNER:.1f}, standoffs to z={STAND_Z:.1f}, screw seat z={CB_Z:.1f}")
