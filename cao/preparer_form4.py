"""Orient the segmented Ø280 meshes for the Form 4, using millimetres."""
import argparse
import csv
from io import StringIO
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

from preparer_kit import PARTS, STL, convert, key

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "impression/Porte_SG1_LCD_280_STL.zip"
BUILD = np.array([200, 125, 210])
# Reserve 8 mm on each XY edge and 20 mm total in Z for the raft and supports.
LIMIT = BUILD - [16, 16, 20]
ELECTRONIC = (
    "Stargate Front Electronic Structural Ring (1x1)",
    "Stargate Electronic Front Bumper Segment (1x1)",
    "Stargate Electronic Front Ring Four (1x8)",
)


def orient(data, name):
    count, = struct.unpack_from("<I", data, 80)
    if not count or len(data) != 84 + 50 * count:
        raise ValueError(f"{name}: binary STL expected")
    facets = np.frombuffer(data, dtype=STL, offset=84).copy()
    pts = facets["points"].astype(float).reshape(-1, 3)
    pts -= (pts.min(axis=0) + pts.max(axis=0)) / 2
    hull = pts[ConvexHull(pts).vertices]
    # The source cap was exported roof down for FDM. Put its inside toward the raft.
    flip = 180 if name.startswith("05_capot_") else 0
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
    facets["points"] = pts.reshape(-1, 3, 3)
    facets["normal"] = facets["normal"].astype(float) @ matrix.T
    size = np.ptp(facets["points"].reshape(-1, 3).astype(float), axis=0)
    if np.any(size > LIMIT):
        raise ValueError(f"{name}: exported size exceeds reserve")
    header = b"Stargate Props - Form 4 - mm".ljust(80, b" ")
    return header + struct.pack("<I", count) + facets.tobytes(), (flip, yaw, tilt, spin), size


def close_kit_mesh(data):
    """Join touching solids and remove enclosed voids before a resin print."""
    from manifold3d import Error, Manifold, Mesh64, OpType

    triangles = np.frombuffer(data, dtype=STL, offset=84)["points"].astype(float)
    vertices, faces = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    source = Manifold(Mesh64(vertices, faces.reshape(-1, 3).astype(np.uint64)))
    if source.status() != Error.NoError:
        raise ValueError(f"Original mesh: {source.status()}")
    shells = [s for s in source.as_original().simplify(.001).decompose() if s.volume() > 0]
    # Some decorative ribs meet the body exactly edge-to-edge. A small overlap
    # (0.01% around each component's centre) makes that joint printable.
    for scale in (1, 1.0001):
        adjoining = []
        for shell in shells:
            box = shell.bounding_box()
            centre = (np.array(box[:3]) + box[3:]) / 2
            adjoining.append(shell.translate(-centre).scale(scale).translate(centre))
        solid = Manifold.batch_boolean(adjoining, OpType.Add).as_original().simplify(.0005)
        exterior = [s for s in solid.decompose() if s.volume() > 0]
        if len(exterior) == 1:
            break
    else:
        raise ValueError("Disconnected source after joining shells")
    mesh = exterior[0].to_mesh64()
    vertices = np.array(mesh.vert_properties[:, :3])
    faces = np.asarray(mesh.tri_verts)
    # STL has no vertex indices. Separate vertex fans that touch at only one
    # point, so they remain distinct when coordinates are serialized as float32.
    _, inv, counts = np.unique(vertices.astype("<f4"), axis=0, return_inverse=True,
                               return_counts=True)
    for i in np.flatnonzero(counts[inv] > 1):
        neighbours = np.unique(faces[np.any(faces == i, axis=1)])
        direction = vertices[neighbours].mean(axis=0) - vertices[i]
        vertices[i] += .0005 * direction / np.linalg.norm(direction)
    facets = np.zeros(len(faces), dtype=STL)
    facets["points"] = vertices[faces]
    points = facets["points"].astype(float)
    normals = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    length = np.linalg.norm(normals, axis=1)
    if np.any(length == 0) or not np.isfinite(points).all():
        raise ValueError("Invalid STL facets after repair")
    facets["normal"] = normals / length[:, None]
    return data[:80] + struct.pack("<I", len(faces)) + facets.tobytes()


def kit_key(name):
    return re.sub("[^a-z0-9]", "", name.lower())


def kit_meshes(folder):
    files = {kit_key(p.stem): p for p in folder.rglob("*") if p.suffix.lower() == ".stl"}
    with TemporaryDirectory() as work:
        for index, name in enumerate([*PARTS, *ELECTRONIC], 1):
            if kit_key(name) not in files:
                raise ValueError(f"Original missing: {name}")
            qty = PARTS.get(name, 1)
            if "Main Structural" in name or ("Exterior" in name and ("One" in name or "Four" in name)):
                qty = 8
            label = "_".join(name.split(" (")[0].split())
            dest = Path(work) / f"{index:02d}_{label}_x{qty}.stl"
            convert(files[kit_key(name)], dest, "ring four" in key(name), key(name).startswith("pins"))
            data = dest.read_bytes()
            if "Structural Ring" in name or "Exterior Ring Two" in name or "Exterior Ring Three" in name:
                data = close_kit_mesh(data)
            yield f"STL/04_facade_Gatebuilder/{dest.name}", data, qty


def write(archive, name, data):
    entry = ZipInfo(name, date_time=(2026, 12, 7, 0, 0, 0))
    entry.compress_type = ZIP_DEFLATED
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data)


def build(output, kit_folder):
    with TemporaryDirectory(dir=output.parent) as temp:
        target = Path(temp) / "form4.zip"
        report = StringIO()
        rows = csv.writer(report)
        rows.writerow(["STL", "quantite", "rotation_X_deg", "rotation_Z_deg", "inclinaison_Y_deg", "rotation_plateau_Z_deg",
                       "X_mm", "Y_mm", "Z_mm"])
        with ZipFile(SOURCE) as src, ZipFile(target, "w") as archive:
            def add(name, data, qty):
                stl, angles, size = orient(data, Path(name).name)
                write(archive, name, stl)
                rows.writerow([name, qty, *angles, *(f"{v:.2f}" for v in size)])
            for name in sorted(src.namelist()):
                if name.endswith(".stl") and not (kit_folder and "/02_facade_autonome/" in name):
                    qty = 4 if Path(name).name in ("02_eclisse.stl", "03_bride_vitre.stl") else 1
                    add(name, src.read(name), qty)
            if kit_folder:
                for name, data, qty in kit_meshes(kit_folder):
                    add(name, data, qty)
            write(archive, "encombrements.csv", report.getvalue())
            for name in ["form4.md", "montage.md", "gatebuilder.md", "credits.md", "percage_socle.svg"]:
                write(archive, f"docs/{name}", (ROOT / "docs" / name).read_bytes())
            write(archive, "LIRE_MOI.txt", "Commencer par docs/form4.md. Unités : mm. Échelle : 100 %.\n")
        target.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sortie", type=Path, help="Nouvelle archive ZIP")
    parser.add_argument("--gatebuilder", type=Path, help="Dossier des STL binaires originaux")
    args = parser.parse_args()
    if args.sortie.exists() or not args.sortie.parent.is_dir():
        parser.error("Choisir un nouveau fichier ZIP dans un dossier existant.")
    build(args.sortie, args.gatebuilder)
