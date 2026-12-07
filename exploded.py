# esp32-S3-ws4-3d_case v1.0.1
"""Exploded front view of the tray, a placeholder board and the sleeve."""
import sys, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cabby_case as C
from preview import shaded

OUT = sys.argv[1] if len(sys.argv) > 1 else "preview"
m = C.OUTER / 2 + 2; ym = (C.OB - 2, m)
tv, tf = C.mesh(C.body, (-m, m), ym, (-1, C.DEPTH + 1), 0.7)
def board(x, y, z):
    # simplified from Waveshare's STEP model: glass, LCD, PCB, terminal block, studs
    g = C.extrude(C.rrect2(x, y, C.GLASS, C.GLASS, 0.3), z, C.GF - C.GLASS_T, C.GF)
    l = C.extrude(C.rrect2(x, y, 75.4, 76.9, 0.5, 0, 1.05), z, C.GF - 3.2, C.GF - 0.8)
    p = C.extrude(C.rrect2(x, y, 74.5, 76.5, 1, 0, 0.97), z, C.GF - C.PCB_D, C.GF - 3.2)
    t = C.box(x, y, z, -18.65, 17.35, -26.5, -17.3, C.GF - C.TERM_D, C.GF - C.PCB_D)
    s = np.minimum(np.minimum(g, l), np.minimum(p, t))
    for (cx, cy) in C.STANDOFFS:
        s = np.minimum(s, C.extrude(C.circle2(x, y, 2.7, cx, cy), z, C.GF - C.STUD_D, C.GF - C.PCB_D))
    return s
bv, bf = C.mesh(board, (-m, m), ym, (C.GF - C.TERM_D - 1, C.GF + 1), 0.5)
fig = plt.figure(figsize=(10, 9), facecolor="white")
ax = fig.add_subplot(projection="3d")
E = 45
for (v, f, col, dz) in [(tv, tf, "#4a90c2", 0), (bv, bf, "#2f3b2f", E)]:
    v = v.copy(); v[:, 2] += dz
    shaded(ax, v, f, col, 22, -58)
allv = np.vstack([tv, bv + [0, 0, E]])
lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2
ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
ax.legend(handles=[Patch(color="#4a90c2", label="case (on the wall)"), Patch(color="#2f3b2f", label="board, goes in from the front")], loc="upper left")
ax.set_title(f"Cabby case, flush front: {C.OUTER:.1f} x {C.OUT_H:.1f} x {C.DEPTH:.1f} mm")
plt.tight_layout(); plt.savefig(os.path.join(OUT, "exploded.png"), dpi=110)
