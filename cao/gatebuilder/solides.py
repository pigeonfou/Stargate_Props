"""Solides et exports. X vers la droite en façade, Y vers le haut, Z vers l'avant."""
import math
from pathlib import Path
import struct
import numpy as np
from manifold3d import CrossSection as CS, Error, FillRule, Manifold as M, Mesh64, OpType

N = 360
STL = np.dtype([("n", "<f4", 3), ("p", "<f4", (3, 3)), ("a", "<u2")])

def unite(*parts):
    return M.batch_boolean(list(parts), OpType.Add)
def box(x1,y1,z1,x2,y2,z2):
    return M.cube((x2-x1,y2-y1,z2-z1)).translate((x1,y1,z1))
def cyl(x,y,r,z1,z2,n=48):
    return M.cylinder(z2-z1,r,circular_segments=n).translate((x,y,z1))
def tube(ri,ro,z1,z2):
    return (CS.circle(ro,N)-CS.circle(ri,N)).extrude(z2-z1).translate((0,0,z1))
def disk(r,z1,z2):
    return cyl(0,0,r,z1,z2,N)
def prism(contour,z1,z2):
    return CS([np.asarray(contour)],FillRule.EvenOdd).extrude(z2-z1).translate((0,0,z1))
def spin(s,a):
    return s.rotate((0,0,-a))
def polar(r,a):
    a=math.radians(a)
    return r*math.sin(a),r*math.cos(a)
def rod(p,q,r,n=32):
    v=np.subtract(q,p); l=np.linalg.norm(v); u=v/l
    cross=np.cross((0,0,1),u); norm=np.linalg.norm(cross)
    s=M.cylinder(l,r,circular_segments=n)
    if norm>1e-10:
        # Rodrigues rotation; local cylinder Z follows p -> q.
        x,y,z=cross; k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
        mat=np.eye(3)+k+(k@k)*((1-u[2])/(norm*norm))
        return s.transform(np.column_stack((mat,p)))
    if u[2]<0:s=s.rotate((180,0,0))
    return s.translate(p)
def arc(ri,ro,start,end,z1,z2):
    ang=np.linspace(start,end,max(3,math.ceil(end-start)+1))
    return prism([polar(ro,a) for a in ang]+[polar(ri,a) for a in reversed(ang)],z1,z2)
def sector(start,end):
    return prism([(0,0)]+[polar(220,a) for a in np.linspace(start,end,10)],-25,25)
def mesh_read(path):
    data=Path(path).read_bytes()
    if len(data)!=84+50*struct.unpack_from('<I',data,80)[0]:raise ValueError(path)
    return np.frombuffer(data,dtype=STL,offset=84)['p'].astype(float)
def solid(tris):
    v,f=np.unique(tris.reshape(-1,3).round(8),axis=0,return_inverse=True)
    s=M(Mesh64(v,f.reshape(-1,3).astype(np.uint64)))
    if s.status()!=Error.NoError:raise ValueError(s.status())
    return s
def shells(s):
    return sorted(s.decompose(),key=lambda k:k.volume(),reverse=True)
def printable(s,label):
    s=s.as_original().simplify(.009)
    components=shells(s)
    if not components or components[0].volume()<.001:raise ValueError('Pièce vide '+label)
    extra=[round(k.volume(),3) for k in components[1:] if k.volume()>.05]
    if extra:raise ValueError(f'{label}: volumes détachés {extra[:20]}')
    return components[0]
def triangles(s):
    mesh=s.to_mesh64()
    v=np.array(mesh.vert_properties[:,:3]);f=np.asarray(mesh.tri_verts,dtype=np.int64)
    for i in range(32):
        vf=v.astype('f4');_,inv,ct=np.unique(vf,axis=0,return_inverse=True,return_counts=True)
        duplicates=np.flatnonzero(ct[inv]>1)
        if len(duplicates):
            for j in duplicates:
                adj=np.unique(f[np.any(f==j,axis=1)]);d=v[adj].mean(axis=0)-v[j]
                if np.linalg.norm(d)>1e-12:v[j]+=d/np.linalg.norm(d)*.0004*(i+1)
            continue
        t=vf[f].astype(float)
        areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
        lengths=np.stack([np.linalg.norm(t[:,k]-t[:,(k+1)%3],axis=1) for k in range(3)],axis=1)
        # CAD importers discard faces whose height is below their sewing tolerance.
        skinny=np.flatnonzero(areas<2.e-5*lengths.max(axis=1))
        if not len(skinny):return t
        changed=set()
        for row in skinny:
            face=f[row]
            if any(j in changed for j in face):continue
            k=lengths[row].argmax()
            a,b,c=face[k],face[(k+1)%3],face[(k+2)%3]
            along=v[b]-v[a];along/=np.linalg.norm(along)
            delta=v[c]-v[a];offset=delta-along*(delta@along)
            if np.linalg.norm(offset)<1e-12:
                adj=np.unique(f[np.any(f==c,axis=1)]);delta=v[adj].mean(axis=0)-v[c]
                offset=delta-along*(delta@along)
            if np.linalg.norm(offset)<1e-12:
                offset=np.cross(along,(1,0,0) if abs(along[0])<.8 else (0,1,0))
            v[c]+=offset/np.linalg.norm(offset)*(.00015+.000028*i)
            changed.add(c)
    raise ValueError('Fusion de sommets à la précision STL')
def stl_bytes(t):
    rec=np.zeros(len(t),dtype=STL);rec['p']=t
    normals=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);length=np.linalg.norm(normals,axis=1)
    if np.any(length<=0) or not np.isfinite(length).all():raise ValueError('Facette STL dégénérée')
    rec['n']=normals/length[:,None]
    return b'Stargate Props - mm'.ljust(80,b' ')+struct.pack('<I',len(t))+rec.tobytes()
