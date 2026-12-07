"""Anneau monobloc Fortus. Repère de construction : X à droite de face, Y en haut,
Z vers le spectateur. Les pièces exportées sont en millimètres et posées à plat."""
from argparse import ArgumentParser
import json
from math import cos, sin, radians, sqrt
from pathlib import Path
import struct
import numpy as np
from manifold3d import CrossSection as CS, Error, FillRule, Manifold as M, Mesh64, OpType
import cadquery as cq
import chassis as base

HERE = Path(__file__).resolve().parent
SCALE = .411
ELECTRONIC = 4           # 160° horaires, repère 6 sur la figure du manuel V5, p. 3
ANGLES = range(0, 360, 40)
N = 720
STL = np.dtype([("n","<f4",3),("p","<f4",(3,3)),("a","<u2")])

def union(shapes):
    return M.batch_boolean(list(shapes), OpType.Add)

def tube(ri, ro, lo, hi):
    return (CS.circle(ro,N)-CS.circle(ri,N)).extrude(hi-lo).translate((0,0,lo))

def prism(p,lo,hi):
    return CS([np.asarray(p,float)],FillRule.EvenOdd).extrude(hi-lo).translate((0,0,lo))

def cyl(x,y,r,z1,z2):
    return M.cylinder(z2-z1,r,circular_segments=72).translate((x,y,z1))

def block(x,y,z,dx,dy,dz):
    return M.cube((dx,dy,dz)).translate((x,y,z))

def turn(shape, angle):
    return shape.rotate((0,0,-angle))

def front(shape):
    return shape.rotate((0,180,0))

def polar(r,a):
    a=radians(a)
    return r*sin(a), r*cos(a)

def contour(mesh):
    p,idx = mesh.tessellate(.028,.075)
    vertices=np.array([v.toTuple() for v in p])
    return from_triangles(vertices[np.array(idx)])

def from_triangles(tris):
    # OCCT triangulates each B-rep face independently. Weld coincident boundary vertices.
    vertices,index=np.unique(tris.reshape(-1,3).round(8),axis=0,return_inverse=True)
    obj=M(Mesh64(vertices.astype(float),index.reshape(-1,3).astype(np.uint64)))
    if obj.status()!=Error.NoError:
        raise ValueError(f"Maillage source invalide : {obj.status()}")
    return obj

def mesh_read(path):
    data=path.read_bytes()
    if len(data)<84 or len(data)!=84+50*struct.unpack_from('<I',data,80)[0]:
        raise ValueError(f"STL binaire attendu : {path.name}")
    return np.frombuffer(data,dtype=STL,offset=84)['p'].astype(float)

def regularize(shape,tol=.006):
    return shape.as_original().simplify(tol)

def positive_solid(shape):
    # An enclosed void has a negative signed shell volume and remains in the output.
    return [s for s in shape.decompose() if s.volume()>.00001]

def exterior_shell(shape):
    # A fused FDM body does not need sealed assembly-pin holes or other captive
    # pockets. Removing their negative shells preserves all externally open bores.
    shells=sorted(shape.decompose(),key=lambda m:m.volume(),reverse=True)
    if not shells or shells[0].volume()<=0 or any(m.volume()>.0001 for m in shells[1:]):
        raise ValueError(f"Corps disjoint, volumes {[(round(m.volume(),5)) for m in shells[:8]]}")
    return shells[0]

def stl_facets(solid):
    """Preserve distinct vertex fans when rounding exact Booleans to float32 STL."""
    mesh=exterior_shell(solid).to_mesh64()
    vertices=np.array(mesh.vert_properties[:,:3],dtype=float)
    faces=np.asarray(mesh.tri_verts,dtype=np.int64)
    for attempt in range(4):
        rounded=vertices.astype('<f4')
        _,inverse,counts=np.unique(rounded,axis=0,return_inverse=True,return_counts=True)
        duplicates=np.flatnonzero(counts[inverse]>1)
        triangles=rounded[faces].astype(float)
        areas=np.linalg.norm(np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0]),axis=1)
        flat=faces[areas<1e-14]
        if len(duplicates)==0 and len(flat)==0:
            return rounded[faces]
        affected=np.unique(np.r_[duplicates,flat.ravel()])
        # Contract only singular vertices towards their own one-ring. Distinct
        # fans then retain distinct STL coordinates. Displacement < 0.006 mm.
        for index in affected:
            neighbours=np.unique(faces[np.any(faces==index,axis=1)])
            vector=vertices[neighbours].mean(axis=0)-vertices[index]
            length=np.linalg.norm(vector)
            if length<1.e-10:raise ValueError("Éventail de sommets indéterminé")
            vertices[index]+=vector/length*(.00035*(attempt+1))
    raise ValueError("Sommets indissociables en simple précision")

def export_stl(path,shape,flatten=True):
    shape=exterior_shell(regularize(shape,.003))
    if shape.status()!=Error.NoError:
        raise ValueError(f"{path.name} : maillage invalide")
    if flatten:
        b=shape.bounding_box()
        shape=shape.translate((-(b[3]+b[0])/2,-(b[4]+b[1])/2,-b[2]))
    poly=stl_facets(shape)
    rec=np.zeros(len(poly),dtype=STL);rec['p']=poly
    normals=np.cross(poly[:,1].astype(float)-poly[:,0],poly[:,2].astype(float)-poly[:,0])
    length=np.linalg.norm(normals,axis=1)
    if (length==0).any():raise ValueError(f"{path.name} : triangle dégénéré")
    rec['n']=normals/length[:,None]
    path.write_bytes(b'Stargate Props full_ring - mm'.ljust(80,b' ')+struct.pack('<I',len(poly))+rec.tobytes())
    result=from_triangles(mesh_read(path))
    if len(result.decompose())!=1: raise ValueError(f"{path.name} : plusieurs coques")
    b=result.bounding_box();size=np.array(b[3:])-b[:3]
    assert np.all(size<=[406,355,406]) and abs(b[2])<.01
    print(path.name,*np.round(size,3),len(poly),flush=True)
    return list(np.round(size,3))

def housing():
    s=base.disk(0,0,140,0,14).cut(base.disk(0,0,103.5,-1,16),base.disk(0,0,121.5,2.4,13))
    holes=base.angular_holes(131,base.LID_ANGLES)+base.angular_holes(130,base.CLIP_ANGLES)+base.arm_anchors()
    for x,y in holes:s=s.cut(base.disk(x,y,1.3,4,10.2))
    for sign in (-1,1):
        for x in (49,62):
            y=-sqrt(140**2-x**2)
            s=s.cut(base.upright_bore(sign*x,8,-144,y+154,1.3))
    return front(contour(s.clean()))

def common_parts():
    lids=[base.cover(q).solid for q in range(4)]
    lid=lids[0].fuse(*lids[1:]).clean()
    # The transverse rib makes both PCB arms one detachable yoke.
    rib=base.capsule((-44,-70),(36,-70),8,14,3.6)
    yoke=rib.fuse(base.arm(-1).solid,base.arm(1).solid).clean()
    return {'03_Capot_arriere':front(contour(lid)),
            '04_Support_carte':front(contour(yoke)),
            '05_Bride_vitre_x4':front(contour(base.clip(0).solid)),
            '06_Berceau_G':front(contour(base.foot(-1).solid)),
            '07_Berceau_D':front(contour(base.foot(1).solid))}

def arc(ri,ro,a,b,lo,hi):
    ang=np.linspace(a,b,max(3,int(abs(b-a)*2)+1))
    return prism([polar(ro,t) for t in ang]+[polar(ri,t) for t in ang[::-1]],lo,hi)

def glyph_band(ri,ro,r,lo,surface):
    defs=json.loads((HERE/'glyphes.scad').read_text().split('glyphes =',1)[1].strip().rstrip(';'))
    assert len(defs)==39
    features=[tube(ri,ro,lo,surface)]
    for i,(points,paths) in enumerate(defs):
        points=np.array(points)*9.15
        symbol=CS([points[indices] for indices in paths],FillRule.EvenOdd)
        mark=symbol.extrude(.75).translate((0,r,surface-.08))
        a=i*360/39
        features.extend([turn(mark,a),arc(ri+.3,ro-.3,a-180/39-.15,a-180/39+.15,surface-.05,surface+.52)])
    return union(features)

def series(shape):
    return [turn(shape,a) for a in ANGLES]

def led_hole():
    # Open from the removable rear cap to the underside of the optical insert.
    return cyl(0,130.3,2.15,-15,12)

def native():
    face=union([housing(),tube(103.5,140,-.16,3),tube(103.5,105.6,2.9,4.2),
                tube(119,120.5,2.9,4.15),tube(137.8,139.75,2.9,4.45),
                glyph_band(106.5,118.6,113.1,2.8,3.18)]+
               [arc(121.3,137.6,i+.2,i+4.8,2.9,4.08) for i in range(0,360,5)])
    frame=prism([(-13.4,138.6),(13.4,138.6),(10.4,128.6),(4.3,120.4),
                 (-4.3,120.4),(-10.4,128.6)],2.85,5.55)
    outline=CS([np.array([[-7.8,137.4],[7.8,137.4],[2.5,122.4],[-2.5,122.4]])],FillRule.EvenOdd)
    # Lens seats on a shoulder. The removable tube receives a 3 mm LED from behind.
    lens=outline.extrude(1.34).translate((0,0,5.18))
    lens=lens+cyl(0,130.3,2.5,2.0,5.32)
    lens=lens-cyl(0,130.3,1.65,1.8,5.30)
    pocket=outline.offset(.25).extrude(8).translate((0,0,5.05))+cyl(0,130.3,2.75,1.85,9)
    body=(face+union(series(frame)))-union(series(pocket+led_hole()))
    return body,lens

def filekey(name):
    import re
    return re.sub(r'[^a-z0-9]','',name.lower())

class Kit:
    def __init__(self,directory):
        self.files={filekey(p.stem):p for p in directory.rglob('*') if p.suffix.lower()=='.stl'}
    def read(self,name,shift=(0,0,0),lip=False):
        f=self.files.get(filekey(name))
        if f is None:raise FileNotFoundError(name)
        pts=(mesh_read(f)+shift)*SCALE
        if lip:
            r=np.linalg.norm(pts[:,:,1:],axis=2);rmin=r.min()
            if abs(rmin-102.33)>.25:raise ValueError("Échelle ou origine inattendue")
            pts[:,:,1:]*=(1+(103.5-rmin)*np.clip((104.72-r)/(104.72-rmin),0,1)/r)[:,:,None]
        return regularize(from_triangles(pts[:,:,[1,2,0]]),.009)

def printable_pose(name,s):
    if name.startswith('03'):return s # roof on bed in front coordinates
    if name.startswith(('04','05')):return front(s)
    if name.startswith('06') or name.startswith('07'):return front(s).rotate((90,0,0))
    return s

def gatebuilder(directory):
    kit=Kit(directory)
    main=kit.read('Stargate Front Main Structural Ring (1x8)',(0,-113.63490295,239.661026))
    electronic=kit.read('Stargate Front Electronic Structural Ring (1x1)')
    inner=kit.read('Stargate Front Exterior Ring Four (x8)',lip=True)
    inner_e=kit.read('Stargate Electronic Front Ring Four (1x8)',lip=True)
    outer=kit.read('Stargate Front Exterior Ring One (x9)')
    two=kit.read('Stargate Front Exterior Ring Two (x9)')
    three=kit.read('Stargate Front Exterior Ring Three (x9)')
    bumper=kit.read('Stargate Electronic Front Bumper Segment (1x1)',(0,0,-50))
    read_chevron=lambda n:kit.read(f'Chevron {n} (1x9)')
    fixed_wings=union([read_chevron(side+' Blade') for side in ('Left','Right')])
    original_face=union([read_chevron(n) for n in ('Central Bracket','Central Light Cover',
                         'Slotted V Bracket','Left Inner Side Light','Right Inner Side Light')])
    # Split the optical group at a service shoulder. Its original lower mounts stay fixed.
    foundation,top=original_face.split_by_plane((0,0,-1),-6.12)
    seat=original_face.project().simplify(.025)
    bridge=prism([(-5.3,138.9),(5.3,138.9),(5.3,136.0),(12.0,134.0),(6.0,123),
                  (0,118.3),(-6.0,123),(-12.0,134.0),(-5.3,136.0)],6.39,7.36)
    face=(top ^ block(-20,110,6.39,40,33,8))+bridge+cyl(0,130.3,2.55,3.8,7.5)
    face=face-cyl(0,130.3,1.67,3.7,7.55)
    pocket=face.trim_by_plane((0,0,1),6.38).project().simplify(.02).offset(.25)
    pocket=pocket.extrude(10).translate((0,0,6.12))+cyl(0,130.3,2.85,3.55,12)
    fittings=union([fixed_wings,foundation,seat.extrude(.85).translate((0,0,4.78)),
                    fixed_wings.project().simplify(.03).extrude(.84).translate((0,0,4.78))])
    common=union([two,three,fittings])
    plain=union([main,inner,outer,common]);service=union([electronic,inner_e,common])
    print("Union des huit secteurs standard et du secteur électronique 6…",flush=True)
    sectors=union([turn(service if i==ELECTRONIC else plain,a) for i,a in enumerate(ANGLES)])
    backing=union([housing(),tube(103.5,138,-.18,.40),
                   tube(104.94,109.48,.2,6.51),tube(121.34,134.5,.20,6.40),
                   tube(136.0,138.65,.18,5.40),glyph_band(109.90,120.93,115.40,.17,4.24)])
    assembled=sectors+backing
    # Front extraction keeps the lower trim clear of the desktop. The two
    # outer blades that overhang this particular hatch travel with the hatch.
    wings_foot=fixed_wings.project().simplify(.025).extrude(.96).translate((0,0,4.58))
    bumper=(bumper+fixed_wings+wings_foot)-pocket
    runway=bumper.project().simplify(.018).offset(.26)
    hatch_clear=runway.extrude(14).translate((0,0,-.17))
    bolt_tools=[]
    for a in (-10,10):
        x,y=polar(137.35,a)
        bolt_tools.extend([cyl(x,y,1.18,-15,.08),cyl(x,y,2.05,-14.2,-11.9)])
        bumper=bumper-cyl(x,y,.82,-.1,3.4)
    # Back access to electronics behind the lower-right segment, outside the glass.
    hatch_clear=union([hatch_clear,block(7.5,124.4,-14.5,19,6,16),
                       block(10,128,-1,6,10.5,3.8),union(bolt_tools)])
    assembled=assembled-union(series(pocket+led_hole())+[turn(hatch_clear,160)])
    return assembled,face,turn(bumper,160)

def assert_clear(a,b,label):
    if (a^b).volume()>.0001:raise ValueError(f"Interférence : {label} {(a^b).volume():.5f} mm3")

def build(output,source=None):
    output.mkdir(parents=True,exist_ok=True)
    common=common_parts()
    hatch=None
    if source: body,lens,hatch=gatebuilder(source)
    else: body,lens=native()
    body=exterior_shell(body)
    lens=exterior_shell(lens)
    if hatch is not None:hatch=exterior_shell(hatch)
    service=[turn(lens,a) for a in ANGLES]
    # Check installed and withdrawn positions of every optical insert and of the hatch.
    for a,optic in zip(ANGLES,service):
        for dz in (0,.25,1,3,7,12):
            assert_clear(body,optic.translate((0,0,dz)),f"optique {a}° course {dz}")
    if hatch is not None:
        for dz in (0,.25,1,3,6,12,18):
            moving=hatch.translate((0,0,dz))
            assert_clear(body,moving,f"trappe course {dz}")
            for name,obj in common.items():assert_clear(obj,moving,name+" / trappe")
        for optic in service:assert_clear(hatch,optic,"trappe / optique")
    from itertools import combinations
    for (n,p),(k,q) in combinations(common.items(),2):assert_clear(p,q,n+' / '+k)
    for name,obj in common.items():assert_clear(body,obj,name)
    for name,obj in base.envelopes().items():
        fixture=front(contour(obj))
        assert_clear(body,fixture,name)
        for label,part in common.items():assert_clear(part,fixture,label+' / '+name)
    # Axial insertion of the glass, after removing cap, yoke and retaining clips.
    disk=M.cylinder(1.4,base.GLASS_D/2,circular_segments=N).translate((0,0,-4.3))
    assert_clear(body,M.cylinder(60,base.GLASS_D/2,circular_segments=N).translate((0,0,-62.9)),'trajet de la vitre')
    assert_clear(body,disk,'verre en place')
    for obj in (body,lens):
        pos=positive_solid(obj)
        if len(pos)!=1:
            print("Coques",[(round(z.volume(),5),np.array(z.bounding_box()).round(2).tolist()) for z in sorted(pos,key=lambda t:t.volume(),reverse=True)[:12]],flush=True)
            raise ValueError('Composant disjoint')
    pieces={'01_Anneau_fixe':body,'02_Cabochon_x9':lens,**common}
    if hatch is not None:pieces['08_Trappe_electronique']=hatch
    sizes={name:export_stl(output/(name+'.stl'),printable_pose(name,obj)) for name,obj in pieces.items()}
    (output/'dimensions_mm.json').write_text(json.dumps(sizes,indent=2)+'\n')

if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('sortie',type=Path)
    ap.add_argument('--gatebuilder',type=Path,help='Répertoire des STL originaux du kit, avant toute réduction')
    args=ap.parse_args()
    from tempfile import TemporaryDirectory
    output=args.sortie.resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        ap.error("Choisir un nouveau répertoire de sortie vide.")
    with TemporaryDirectory(dir=output.parent) as temp:
        staging=Path(temp)/'STL'
        build(staging,args.gatebuilder)
        from verifier_full_ring import main as verify
        verify(staging)
        staging.replace(output)
