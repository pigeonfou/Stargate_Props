"""Contrôle des solides fermés, des homologues STEP et des poses Form 4 livrées."""
import argparse
import csv
from pathlib import Path
import struct
import numpy as np
from solides import STL

def shell_sizes(step):
    sizes=[];count=0;disks=0
    with step.open('rb') as stream:
        for line in stream:
            if b"=FACE_SURFACE(" in line:count+=1
            elif b"=CLOSED_SHELL(" in line:
                if count<4: raise ValueError(f"{step}: coque vide")
                sizes.append(count);count=0
            elif b"=FACETED_BREP(" in line:disks+=1
            elif b'NAN' in line.upper():raise ValueError(f"{step}: valeur indéfinie")
    if len(sizes)!=disks or not sizes or count:raise ValueError(step)
    return sizes

def check_cad_reader(step,expected):
    from OCP.STEPControl import STEPControl_Reader
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    reader=STEPControl_Reader()
    if reader.ReadFile(str(step))!=IFSelect_RetDone or not reader.TransferRoots():
        raise ValueError(f"{step}: échec de réouverture CAO")
    objects=TopExp_Explorer(reader.OneShape(),TopAbs_SOLID)
    count=0
    while objects.More():
        count+=1
        objects.Next()
    if count!=expected:
        raise ValueError(f"{step}: {count} solides relus, {expected} attendus")


def verify(folder,open_cad=False):
    files=sorted(folder.rglob('*.stl'));steps={p.with_suffix('.stl') for p in folder.rglob('*.step')}
    if set(files)!=steps or not files:raise ValueError('STL et STEP incomplets')
    rows=list(csv.DictReader((folder/'01_Form4/Nomenclature.csv').open(encoding='utf-8-sig'),delimiter=';'))
    wanted={r['Piece']:r for r in rows}
    if set(wanted)!={p.stem for p in (folder/'01_Form4').glob('*.stl')}:raise ValueError('Nomenclature')
    for p in files:
        buffer=p.read_bytes()
        count,=struct.unpack_from('<I',buffer,80)
        if len(buffer)!=84+50*count:raise ValueError(p)
        records=np.frombuffer(buffer,dtype=STL,offset=84)
        if not np.isfinite(records['n']).all():raise ValueError(p)
        tris=records['p'].astype(float);sizes=shell_sizes(p.with_suffix('.step'))
        if count!=sum(sizes):raise ValueError(p)
        if open_cad:check_cad_reader(p.with_suffix('.step'),len(sizes))
        if len(sizes)>1 and p.stem!='Porte_SG1_assemblee':raise ValueError(f'{p}: plusieurs corps')
        start=0
        for n in sizes:
            t=tris[start:start+n];start+=n
            vertices,index=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
            f=index.reshape(-1,3);v=len(vertices)
            area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
            if np.min(area)<=0:raise ValueError(f'{p}: triangles plats')
            edges=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
            oriented=edges[:,0]*v+edges[:,1];reverse=edges[:,0]+v*edges[:,1]
            signed=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6
            if (signed<=0 or len(np.unique(oriented))!=len(oriented) or
                    not np.array_equal(np.sort(oriented),np.sort(reverse))):
                raise ValueError(f'{p}: orientation ou fermeture')
        if p.parent.name=='01_Form4':
            vertices=tris.reshape(-1,3);size=np.ptp(vertices,axis=0);row=wanted[p.stem]
            if (np.any(size>[184,109,190]) or abs(vertices[:,2].min())>.005 or
                not np.allclose(size,[float(row[k]) for k in ('X_mm','Y_mm','Z_mm')],atol=.0051)):
                raise ValueError(f'{p}: encombrement')
    print(f'{len(files)} couples STL/STEP vérifiés, {len(rows)} références Form 4, '
          f'{sum(int(r["Quantite"]) for r in rows)} pièces à imprimer.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('sortie',type=Path)
    cli.add_argument('--ouvrir-step',action='store_true',help='Relire tous les solides avec Open CASCADE (cadquery-ocp).')
    args=cli.parse_args();verify(args.sortie,args.ouvrir_step)
