# esp32-S3-ws4-3d_case v1.0.0
"""Checks each STL: size, where it sits, and that it is a closed solid."""
import sys, glob, struct
import numpy as np

for p in sorted(glob.glob(sys.argv[1] + "/*.stl")):
    with open(p, "rb") as fh:
        fh.read(80)
        n = struct.unpack("<I", fh.read(4))[0]
        d = np.frombuffer(fh.read(), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    v = d["v"].reshape(-1, 3).astype(np.float64)
    q = np.round(v / 1e-4).astype(np.int64)
    _, idx = np.unique(q, axis=0, return_inverse=True)
    idx = idx.reshape(-1, 3)
    e = np.sort(np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    tri = v.reshape(-1, 3, 3)
    vol = np.sum(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2]))) / 6
    lo, hi = v.min(0), v.max(0)
    print(f"{p.split('/')[-1]:26s} {n:7d} tris  {hi[0]-lo[0]:5.1f} x {hi[1]-lo[1]:5.1f} x {hi[2]-lo[2]:5.1f} mm"
          f"  bed z={lo[2]:+.2f}  volume {vol/1000:6.2f} cm3  bad edges {int(np.sum(cnt != 2))}")
