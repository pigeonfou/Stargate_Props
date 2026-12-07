"""Contrôle du STL réellement livré, relu en précision float32."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from full_ring import mesh_read

def verify(path):
    t=mesh_read(path)
    verts,ind=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    faces=ind.reshape(-1,3)
    if not np.isfinite(verts).all():raise ValueError(f"{path}: coordonnées invalides")
    area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
    if not np.all(area>1e-14):raise ValueError(f"{path}: triangle dégénéré")
    edges=np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]))
    _,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    _,oriented=np.unique(edges,axis=0,return_counts=True)
    if (count!=2).any() or (oriented!=1).any():
        raise ValueError(f"{path}: incidence {np.unique(count,return_counts=True)}")
    graph=coo_matrix((np.ones(len(edges),dtype='uint8'),(edges[:,0],edges[:,1])),shape=(len(verts),len(verts)))
    if connected_components(graph,directed=False,return_labels=False)!=1:
        raise ValueError(f"{path}: coque disjointe")
    vol=np.sum(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])))/6
    size=np.ptp(verts,axis=0)
    if vol<=0 or np.any(size>[406,355,406]) or abs(verts[:,2].min())>.005:
        raise ValueError(f"{path}: orientation ou dimensions")
    if path.name.startswith('01_'):
        if np.max(np.abs(size[:2]-280))>.05:raise ValueError("Enveloppe extérieure")
        inner=np.linalg.norm(verts[:,:2],axis=1).min()*2
        if abs(inner-207)>.1:raise ValueError(f"Fenêtre de façade : {inner}")
    return len(faces),size

def main(folder):
    expected={'01_Anneau_fixe','02_Cabochon_x9','03_Capot_arriere','04_Support_carte',
              '05_Bride_vitre_x4','06_Berceau_G','07_Berceau_D'}
    files=sorted(folder.glob('*.stl'));names={f.stem for f in files}
    if names not in (expected,expected|{'08_Trappe_electronique'}):
        raise ValueError("Jeu de pièces incomplet ou inattendu")
    for f in files:
        count,dims=verify(f)
        print(f'{f.name} : 1 coque fermée, {count} triangles, '+ ' × '.join(f'{v:.3f}' for v in dims)+' mm')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('dossier',type=Path)
    main(p.parse_args().dossier)
