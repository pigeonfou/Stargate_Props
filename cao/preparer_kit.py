"""Préparer localement les STL binaires originaux de Gatebuilder pour la porte Ø280."""
import argparse
from pathlib import Path
import struct
import numpy as np

ZOOM = 0.411
WINDOW = 207.0
BLEND_R = 104.72
# Nomenclature pour la variante sans éclairage du kit ; rétroéclairage fourni par la dalle.
PARTS = {"Stargate Front Main Structural Ring (1x8)":9,
         "Stargate Front  Exterior Ring One (x9)":9,
         "Stargate Front  Exterior Ring Two (x9)":9,
         "Stargate Front  Exterior Ring Three (x9)":9,
         "Stargate Front  Exterior Ring Four (x8)":9,
         "Chevron Central Bracket (1x9)":9, "Chevron Central Light Cover (1x9)":9,
         "Chevron Left Blade (1x9)":9, "Chevron Right Blade (1x9)":9,
         "Chevron Left Inner Side Light (1x9)":9, "Chevron Right Inner Side Light (1x9)":9,
         "Chevron Slotted V Bracket (1x9)":9, "Pins 10MM and 5MM":1, "Pins 6.1 MM":1}
STL = np.dtype([("normal","<f4",3),("points","<f4",(3,3)),("attribute","<u2")])

def key(name):
    return " ".join(name.lower().split())

def convert(source, dest, inner_lip, is_pin):
    data = source.read_bytes()
    if len(data)<84 or len(data)!=84+50*struct.unpack_from("<I",data,80)[0]:
        raise ValueError(f"{source.name} : fournir le STL binaire original.")
    tris=np.frombuffer(data,dtype=STL,offset=84).copy()
    pts=tris["points"].astype("float64")*ZOOM
    if inner_lip:
        r=np.linalg.norm(pts[:,:,1:],axis=2)
        rmin=float(r.min())
        if not (102.1<rmin<102.6):
            raise ValueError(f"Origine ou échelle inattendue sur {source.name}, rayon {rmin:.2f} mm")
        # Ramp to zero before the mating profile. Preserve all points outside BLEND_R.
        weight=np.clip((BLEND_R-r)/(BLEND_R-rmin),0,1)
        pts[:,:,1:]*=(1+(WINDOW/2-rmin)*weight/r)[:,:,None]
    if not is_pin:
        pts=pts[:,:,[1,2,0]]
    pts-=pts.min(axis=(0,1))
    tris["points"]=pts
    normals=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    length=np.linalg.norm(normals,axis=1)
    tris["normal"]=normals/np.where(length>0,length,1)[:,None]
    dest.write_bytes(b"Stargate Props - adaptation locale LCD 207".ljust(80,b" ")+
                     struct.pack("<I",len(tris))+tris.tobytes())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originaux",type=Path)
    parser.add_argument("sortie",type=Path)
    args=parser.parse_args()
    src=args.originaux.resolve()
    dst=args.sortie.resolve()
    if dst==src or src in dst.parents or (dst.exists() and any(dst.iterdir())):
        parser.error("Choisir un nouveau dossier de sortie vide, hors du dossier des originaux.")
    files={key(p.stem):p for p in src.rglob("*") if p.is_file() and p.suffix.lower()==".stl"}
    missing=[name for name in PARTS if key(name) not in files]
    if missing:
        parser.error("STL originaux manquants : "+", ".join(missing))
    dst.mkdir(parents=True,exist_ok=True)
    for i,(name,qty) in enumerate(PARTS.items(),1):
        p=files[key(name)]
        label=name.split(" (")[0].replace("  "," ").replace(" ","_")
        convert(p,dst/f"{i:02d}_{label}_x{qty}.stl","ring four" in key(name),key(name).startswith("pins"))
    print(f"{len(PARTS)} fichiers préparés dans {dst}. Importer à 100 %.")
if __name__=="__main__":
    main()
