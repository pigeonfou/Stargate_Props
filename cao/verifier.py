"""Contrôles des maillages imprimables et des volumes assemblés (mm)."""
from itertools import combinations
from pathlib import Path
import struct
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from chassis import parts, envelopes, GLASS_D, POCKET_D, WINDOW_D, LID_TOP, RIM

def overlap(a,b):
    u,v=a.BoundingBox(),b.BoundingBox()
    if any(min(getattr(u,k+'max'),getattr(v,k+'max'))-
           max(getattr(u,k+'min'),getattr(v,k+'min'))<.001 for k in 'xyz'):
        return 0
    return sum(s.Volume() for s in a.intersect(b).Solids())

def mesh(path):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*n,path
    dtype=np.dtype([('n','<f4',3),('p','<f4',(3,3)),('attr','<u2')])
    tris=np.frombuffer(data,dtype=dtype,offset=84)['p'].astype(float)
    vertices,ind=np.unique(tris.reshape(-1,3).round(5),axis=0,return_inverse=True)
    faces=ind.reshape(-1,3)
    assert np.isfinite(vertices).all() and len(faces)>3,path
    edges=np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
    _,ct=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert (ct==2).all(),(path.name,"arêtes ouvertes ou non-manifold",np.unique(ct,return_counts=True))
    graph=coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(vertices),)*2)
    assert connected_components(graph,directed=False,return_labels=False)==1,path
    _,count_dir=np.unique(edges,axis=0,return_counts=True)
    assert (count_dir==1).all(),(path.name,"orientation incohérente")
    assert np.sum(np.einsum('ij,ij->i',tris[:,0],np.cross(tris[:,1],tris[:,2])))/6>0,path
    size=np.ptp(vertices,axis=0)
    # STL livrés dans leur orientation de découpe pour un plateau de 180 mm.
    assert max(size[:2])<=180,path
    assert size[2]>0 and vertices[:,2].min()>-.01,path
    return size

def main(folder):
    objects=parts()
    fixtures=envelopes()
    conflicts=[]
    pairs=[(p.name,p.solid,q.name,q.solid) for p,q in combinations(objects,2)]
    pairs.extend((p.name,p.solid,n,e) for p in objects for n,e in fixtures.items())
    for name,p,other,q in pairs:
        mm3=overlap(p,q)
        if mm3>.005: conflicts.append((name,other,round(mm3,3)))
    assert not conflicts,conflicts
    assert POCKET_D>GLASS_D and WINDOW_D<208.01 and LID_TOP>33.2
    print(f"{len(objects)} pièces mécaniques, {len(fixtures)} gabarits ; {len(pairs)} comparaisons OK.")
    required={p.name+'.stl' for p in objects}
    for i in range(1,4):
        required.update({f'07_facade_13_glyphes_{i}.stl',f'08_piste_kit_39_{i}.stl'})
    assert required=={p.name for p in folder.glob('*.stl')},'Jeu de STL incomplet ou inattendu'
    for path in sorted(folder.glob('*.stl')):
        print(path.name,np.round(mesh(path),2))
    print("Vérifier sur le kit réel le centrage, les fiches et le serrage des brides.")
if __name__=="__main__":
    main(Path(sys.argv[1]))
