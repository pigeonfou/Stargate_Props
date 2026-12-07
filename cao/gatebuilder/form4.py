"""Orientations individuelles avec 8 mm de marge sur chaque bord XY."""
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from solides import STL
import numpy as np
import struct
LIMIT=np.array([184,109,190])

def orient(data, name):
    count, = struct.unpack_from("<I", data, 80)
    if not count or len(data) != 84 + 50 * count:
        raise ValueError(f"{name}: binary STL expected")
    facets = np.frombuffer(data, dtype=STL, offset=84).copy()
    pts = facets["p"].astype(float).reshape(-1, 3)
    pts -= (pts.min(axis=0) + pts.max(axis=0)) / 2
    hull = pts[ConvexHull(pts).vertices]
    flip = 0
    best = None
    spins = range(0, 180, 15)
    for yaw in range(0, 360, 5):
        for tilt in range(30, 71, 5):
            tilted = Rotation.from_euler("xzy", [flip, yaw, tilt], degrees=True).as_matrix()
            sample = hull @ tilted.T
            height = np.ptp(sample[:, 2])
            if height > LIMIT[2] or (best and round(height, 2) > best[0][0]):
                continue
            for spin in spins:
                on_plate = Rotation.from_euler("z", spin, degrees=True).as_matrix()
                footprint = np.ptp(sample[:, :2] @ on_plate[:2, :2].T, axis=0)
                if np.all(footprint <= LIMIT[:2]):
                    score = (round(height, 2), round(max(footprint / LIMIT[:2]), 5),
                             tilt, yaw, spin)
                    if best is None or score < best[0]:
                        best = score, on_plate @ tilted
    if best is None:
        raise ValueError(f"{name}: no orientation fits {LIMIT} mm")
    (_, _, tilt, yaw, spin), matrix = best
    pts = pts @ matrix.T
    low, high = pts.min(axis=0), pts.max(axis=0)
    pts -= [(low[0] + high[0])/2, (low[1] + high[1])/2, low[2]]
    facets["p"] = pts.reshape(-1, 3, 3)
    facets["n"] = facets["n"].astype(float) @ matrix.T
    size = np.ptp(facets["p"].reshape(-1, 3).astype(float), axis=0)
    if np.any(size > LIMIT):
        raise ValueError(f"{name}: exported size exceeds reserve")
    header = b"Stargate Props - Form 4 - mm".ljust(80, b" ")
    return header + struct.pack("<I", count) + facets.tobytes(), (flip, yaw, tilt, spin), size
