# esp32-S3-ws4-3d_case v1.0.1
"""Checks the case against Waveshare's STEP model: collisions at the final
position and along the path the board takes when it goes in from the front.
Usage: python3 fitcheck.py board_parts.npz"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cabby_case as C
d = np.load(sys.argv[1]); names = d["names"]
pts, owner = [], []
for i, n in enumerate(names):
    w = d[f"p{i}"]
    # densify: add bbox corners and edge midpoints per part (vertices alone miss big flat faces)
    lo, hi = w.min(0), w.max(0)
    g = np.stack(np.meshgrid(*[np.linspace(lo[k], hi[k], 5) for k in range(3)], indexing="ij"), -1).reshape(-1, 3)
    if "TL040" in n or "BOARD" in n or "EVA" in n:   # big thin parts: bbox grid is fine
        pass
    w = np.vstack([w, g]) if (hi - lo).max() < 50 else w
    pts.append(w); owner += [n] * len(w)
P = np.vstack(pts); owner = np.array(owner)
# model -> case coordinates
X = -P[:, 0]; Y = -P[:, 1] - 0.83; Z = C.GF + (P[:, 2] - 3.2)
def hits(dz):
    s = C.body(X, Y, Z + dz)
    bad = s < -0.05
    return bad, s
bad, s = hits(0.0)
print("final position: %d points inside the case" % bad.sum())
for n in sorted(set(owner[bad]))[:20]:
    m = bad & (owner == n); print("   ", n.split("/")[-1][:50], m.sum(), "worst %.2f mm" % s[m].min())
worst = {}
for dz in np.arange(0.5, 40, 0.5):
    b, s = hits(dz)
    for n in set(owner[b]):
        m = b & (owner == n); worst[n] = min(worst.get(n, 0), s[m].min())
print("going in from the front: %d parts touch" % len(worst))
for n, v in sorted(worst.items(), key=lambda t: t[1])[:20]:
    print("   ", n.split("/")[-1][:50], "%.2f mm" % v)
# clearances
print("glass front z %.2f, case front z %.2f" % (C.GF, C.DEPTH))
