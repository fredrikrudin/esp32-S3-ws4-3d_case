# esp32-S3-ws4-3d_case v1.0.0
"""Preview images: 3D views of both parts and a section through the assembly."""
import sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import LightSource

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cabby_case as C

OUT = sys.argv[1] if len(sys.argv) > 1 else "preview"
os.makedirs(OUT, exist_ok=True)

def shaded(ax, v, f, color, elev, azim):
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    k = np.clip(n @ light, 0, 1) * 0.65 + 0.35
    base = np.array(matplotlib.colors.to_rgb(color))
    cols = np.clip(base[None, :] * k[:, None], 0, 1)
    pc = Poly3DCollection(tri, facecolors=cols, edgecolors="none", linewidths=0)
    ax.add_collection3d(pc)
    lo, hi = v.min(0), v.max(0)
    c = (lo + hi) / 2; r = (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()

def views(name, fn, zr, color, flip=False):
    m = C.OUTER / 2 + 2
    v, f = C.mesh(fn, (-m, m), (C.CY - C.OUT_H / 2 - 2, m), zr, 0.6)
    fig = plt.figure(figsize=(12, 6), facecolor="white")
    for i, (el, az, title) in enumerate([(35, -60, "front / top"), (-35, -60, "back / bottom")]):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        shaded(ax, v, f, color, el, az)
        ax.set_title(f"{name}: {title}", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, f"{name}.png"), dpi=110)
    plt.close()

views("body", C.body, (-1, C.DEPTH + 1), "#4a90c2")

# ---- sections through the case with the real board (bounding boxes of its parts from Waveshare's STEP model)
BOARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "board_parts.npz")
bd = np.load(BOARD)
boxes = []
for i, n in enumerate(bd["names"]):
    w = bd[f"p{i}"]; X = -w[:, 0]; Y = -w[:, 1] - 0.83; Z = C.GF + (w[:, 2] - 3.2)
    lo = np.array([X.min(), Y.min(), Z.min()]); hi = np.array([X.max(), Y.max(), Z.max()])
    if "TL040" in n:   # the LCD part includes its flex cable: draw the glass and the module instead
        boxes.append((np.array([-42.1, -42.1, C.GF - 0.7]), np.array([42.1, 42.1, C.GF]), "#111111", "glass"))
        boxes.append((np.array([-37.7, -37.4, C.GF - 3.2]), np.array([37.7, 39.5, C.GF - 0.85]), "#555555", "lcd"))
        continue
    col = "#333333" if "TL040" in n else "#2e8b57" if "BOARD" in n else "#bbbbbb" if "EVA" in n else "#6aa84f"
    boxes.append((lo, hi, col, n))

def section(axis, cut, fname, title):
    res = 0.1
    other = 1 if axis == 0 else 0
    us = np.arange(C.OB - 3, C.OUTER / 2 + 3, res) if other == 1 else np.arange(-C.OUTER / 2 - 3, C.OUTER / 2 + 3, res)
    zs = np.arange(-2, C.DEPTH + 3, res)
    U_, Z = np.meshgrid(us, zs)
    Xg = np.full_like(U_, cut) if axis == 0 else U_
    Yg = U_ if axis == 0 else np.full_like(U_, cut)
    t = C.body(Xg, Yg, Z) <= 0
    fig, ax = plt.subplots(figsize=(7, 9) if other == 1 else (9, 7))
    img = np.ones(t.shape + (3,)); img[t] = matplotlib.colors.to_rgb("#4a90c2")
    ax.imshow(np.transpose(img, (1, 0, 2))[::-1, :], extent=[zs[0], zs[-1], us[0], us[-1]], interpolation="nearest")
    bat = (C.BAT_W if other == 0 else C.BAT_H) / 2; bc = 0 if other == 0 else C.BAT_Y
    if abs(cut - (C.BAT_Y if axis == 1 else 0)) <= (C.BAT_H if axis == 1 else C.BAT_W) / 2:
        ax.add_patch(plt.Rectangle((C.FLOOR, bc - bat), C.BAT_T, 2 * bat, color="#e8c547"))
    for lo, hi, col, n in boxes:
        if lo[axis] <= cut <= hi[axis] and (hi - lo).max() > 0.6:
            ax.add_patch(plt.Rectangle((lo[2], lo[other]), hi[2] - lo[2], hi[other] - lo[other], facecolor=col, edgecolor="none", alpha=0.85))
    ax.axvline(0, color="k", lw=0.8)
    ax.set_xlabel("from the wall (mm)"); ax.set_ylabel("y (mm)" if other == 1 else "x (mm)")
    ax.set_title(title + "\nblue case, yellow LiPo; board parts from Waveshare's 3D model", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(OUT, fname), dpi=110); plt.close()

section(0, 0.0, "section_centre.png", "Vertical section through the middle")
section(0, -C.STANDOFFS[0][0], "section_standoffs.png", "Vertical section through the right-hand standoffs")
section(1, C.PWR_Y, "section_power_button.png", "Horizontal section through the power button")
print("ok")
