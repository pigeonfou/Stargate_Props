"""Parements Gatebuilder d'origine et interfaces de service. Millimètres."""
import json
import re
from solides import *

SCALE=.411
ANGLES=range(0,360,40)
SCREWS=(18,62,102,142,182,222,262,302,342)
CLIPS=(45,135,225,315)

class Kit:
    def __init__(self, path):
        self.files={self.key(p.stem):p for p in Path(path).rglob('*') if p.suffix.lower()=='.stl'}
    @staticmethod
    def key(n):return re.sub('[^a-z0-9]','',n.lower())
    def read(self,name,shift=(0,0,0),lip=False):
        k=self.key(name)
        matches=[v for n,v in self.files.items() if n.startswith(k) and n[len(k):].strip('0123456789x')=='']
        if len(matches)!=1:raise ValueError(f'Original absent ou ambigu: {name}')
        p=(mesh_read(matches[0])+shift)*SCALE
        if lip:
            r=np.linalg.norm(p[:,:,1:],axis=2);ri=r.min()
            if abs(ri-102.33)>.25:raise ValueError(name)
            p[:,:,1:]*=(1+(103.5-ri)*np.clip((104.72-r)/(104.72-ri),0,1)/r)[:,:,None]
        return solid(p[:,:,[1,2,0]]).as_original().simplify(.009)

def glyphs():
    data=json.loads((Path(__file__).parents[1]/'glyphes.scad').read_text().split('glyphes =')[1].strip().rstrip(';'))
    assert len(data)==39
    items=[tube(109.90,120.93,3.98,4.52)]
    for i,(p,paths) in enumerate(data):
        symbol=CS([(np.array(p)*9.15)[ids] for ids in paths],FillRule.EvenOdd)
        a=i*360/39
        items.extend([spin(symbol.extrude(.70).translate((0,115.40,4.50)),a),
                      arc(110.2,120.6,a-180/39-.15,a-180/39+.15,4.50,5.02)])
    return unite(*items)

def cover():
    # The disc overlaps the rear decorative lip. All ornament is integral.
    skin=disk(106.5,-6.50,-5.30)
    features=[tube(19.8,20.55,-6.84,-6.47),tube(22,22.55,-6.72,-6.47)]
    for a in ANGLES:
        for ri in (44,67,88,99):
            features.append(arc(ri,ri+.62,a-18.8,a+18.8,-6.78,-6.46))
        # Flat stepped panels and combs echo the approved graphic.
        for side in (-1,1):
            points=[(r,ang*side+a) for r,ang in [(23,18.3),(46,18.3),(46,16.3),(72,16.3),(72,18.4),(100,18.4)]]
            p=[polar(r,ang) for r,ang in points]
            for u,v in zip(p,p[1:]):
                delta=np.subtract(v,u);norm=np.array([-delta[1],delta[0]])/np.linalg.norm(delta)*.36
                features.append(prism([u+norm,v+norm,v-norm,u-norm],-6.82,-6.46))
        for r in (35,58,79,94):
            for x in (-2.4,-.8,.8,2.4):features.append(spin(box(x-.32,r-1.6,-6.76,x+.32,r+1.6,-6.46),a))
    return unite(skin,*features)

def ring_parts(kit):
    def g(n,*a,**kw):return kit.read(n,*a,**kw)
    fmain=g('Stargate Front Main Structural Ring',(0,-113.63490295,239.661026))
    fe=g('Stargate Front Electronic Structural Ring')
    bmain=g('Stargate Back Main Structural Ring');be=g('Stargate Back Electronic Structural Ring')
    def cladding(rear,e):
        if rear:
            inside=g('Stargate Electronic Back Ring Four' if e else 'Stargate Back Ring Four',lip=True)
            out=g('Stargate Electronic Back Bumper Segment',(0,0,-50)) if e else g('Stargate Back Ring One')
            return unite(be if e else bmain,inside,out,g('Stargate Back Ring Two'),g('Stargate Back Ring Three'),g('Stargate Back Ring Five'))
        inside=g('Stargate Electronic Front Ring Four' if e else 'Stargate Front Exterior Ring Four',lip=True)
        out=g('Stargate Electronic Front Bumper Segment',(0,0,-50)) if e else g('Stargate Front Exterior Ring One')
        return unite(fe if e else fmain,inside,out,g('Stargate Front Exterior Ring Two'),g('Stargate Front Exterior Ring Three'))
    r=lambda n:g('Chevron '+n)
    wings=unite(r('Left Blade'),r('Right Blade'))
    bracket=r('Central Bracket'); lens=r('Central Light Cover')
    v_original=unite(r('Slotted V Bracket'),r('Left Inner Side Light'),r('Right Inner Side Light'))
    # Continuous thin backing ties the two translucent strips into the moving V.
    silhouette=v_original.project().simplify(.012)
    v=unite(v_original.trim_by_plane((0,0,1),6.58),silhouette.extrude(.47).translate((0,0,6.53)))
    # Removable translucent centre includes a short light pipe and a rear LED socket.
    lens=unite(lens.trim_by_plane((0,0,1),7.07),lens.project().simplify(.015).extrude(.32).translate((0,0,7.04)),
               cyl(0,132.6,2.0,4.9,7.50))-cyl(0,132.6,1.58,4.8,7.25)
    lens=printable(lens,'optique')
    lens_cut=lens.project().simplify(.02).offset(.16).extrude(6).translate((0,0,7.02))
    support=unite(wings,bracket,wings.project().simplify(.03).extrude(1.02).translate((0,0,4.5)),
                  bracket.project().simplify(.03).extrude(.90).translate((0,0,4.55)))
    def panel(rear):
        a,b=[cladding(rear,e) for e in (False,True)]
        band=unite(*(spin(b if i==4 else a,ang) for i,ang in enumerate(ANGLES)))
        if rear:
            opaque=unite(support,v_original,r('Central Light Cover'))
            bed=unite(tube(104.6,138.9,-4.95,-.10),tube(105.4,136.4,-6.66,-4.8),
                      tube(108.5,134.5,-7.10,-6.6),tube(136.4,138.65,-5.52,-4.85))
            band=unite(band,bed,*(spin(opaque.mirror((0,0,1)),a) for a in ANGLES))
            # Hollow behind back trim for insertion clearance, then add four glass pad seats.
            band=band-disk(121.52,-5.18,13)-disk(106.66,-6.53,1)
            # Seat lies on the display side of the rear fascia, leaving its outer detailing visible.
            # Cut an annular seat into the panel to support the removable cover from the back.
            band=band-tube(0.01,106.62,-6.86,-5.20)
            # Printed lap on the inside of the frame mates to the outside of the cover.
            land=tube(103.7,108.7,-6.89,-6.50)
            band=unite(band,land)
            for a in CLIPS:
                finger=unite(arc(115.5,124.4,a-2.7,a+2.7,-5.34,-.14),
                             arc(115.5,120.95,a-2.7,a+2.7,-.32,1.47))
                band=unite(band,finger)
            return band
        bed=unite(tube(103.5,139.0,-.02,4.13),tube(104.95,109.48,4.06,6.42),
                  tube(121.34,134.5,4.06,6.42),tube(136.0,138.7,4.06,5.40))
        band=unite(band,bed,glyphs(),*(spin(support,a) for a in ANGLES))
        return band-disk(121.52,-8,3.90)
    f=panel(False); b=panel(True)
    # Parting plane makes the entire rear skin removable; rear half comes off axially.
    f=f.trim_by_plane((0,0,1),0)
    b=b.trim_by_plane((0,0,-1),0)+unite(*(arc(115.5,120.95,a-2.7,a+2.7,-.2,1.47) for a in CLIPS))
    # Top moving carriage is entirely forward of the glass, within its radial guide rails.
    carriage=unite(box(-10.7,129.2,2.80,10.7,133.7,4.35),
                   *(box(x-1.05,130,4.10,x+1.05,132.2,6.53) for x in (-9.1,9.1)),
                   cyl(1.85,133.65,.90,1.24,2.98))-cyl(1.85,133.65,.43,1.0,4.6)
    dowels=unite(*(cyl(x,131.08,.54,3.54,8.73) for x in (-9.1,9.1)))
    mobile=printable(v-dowels,'V mobile')
    carriage=carriage-dowels-rod((1.85,131.4,1.40),(1.85,135.2,1.40),.44)
    moving_outline=silhouette.offset(.23)
    # Preserve the fixed centre by cutting the swept V only, not the space between its arms.
    sweep=CS.batch_boolean([moving_outline.translate((0,-i/10)) for i in range(51)],OpType.Add)
    move_cut=sweep.extrude(5.1).translate((0,0,6.47))
    f=f-move_cut-box(-10.93,123.95,-.1,10.93,134.00,4.58)
    for x in (-9.1,9.1): f=f-box(x-1.28,124.75,4.25,x+1.28,132.45,7.40)
    # Rear-accessible idler and cable chamber. Retained by a removable rear pin/screw.
    f=f-box(-1,121.55,-.2,12.8,128.6,2.76)-box(.30,124.7,-.2,3.70,135.0,3.12)
    f=f-cyl(5.5,125.45,4.02,-.1,2.82)-cyl(5.5,125.45,.82,2.70,5.40)
    pulley=unite(cyl(5.5,125.45,3.65,.42,.80),cyl(5.5,125.45,3.47,.76,1.98),
                 cyl(5.5,125.45,3.65,1.95,2.30))-cyl(5.5,125.45,1.09,.2,2.5)
    # Spring connects fixed pin at Y136.9 to moving lug. Drill access from rear.
    spring_clear=box(-6.0,124.0,-.06,-2.4,138.9,3.18)
    f=f-spring_clear
    f=unite(f,cyl(-4.2,137.38,.75,.30,4.15))
    lug=cyl(-4.2,131.35,.72,.56,3.55)
    carriage=unite(carriage,lug)
    rails=unite(*(box(x,124.15,-.45,x+.9,133.82,2.53) for x in (-10.55,9.68)))
    b=unite(b,rails)-cyl(5.5,125.45,2.18,-1.9,.05)
    # Continuous rear-accessible harness trench and branches to the three optical wells.
    wiring=tube(126.3,128.55,-1.85,.05)
    for a in ANGLES:
        wiring=unite(wiring,spin(box(-9.8,126.2,-1.86,9.8,130,.05),a),
                     spin(box(-1.5,126.8,-1.86,1.5,133.4,.05),a))
    b=b-wiring-box(20,-139,-1.9,22.9,-124,.1)
    # Split cable duct: lay in OD 1.5 mm sheath from the rear, with a bore at the bottom.
    duct=arc(127.0,129.0,13,157,-.15,2.28)
    path=[(*polar(128,13),1.25),(18,123.2,1.25),(12.8,121.98,1.25),(5.5,121.98,1.25)]
    for p,q in zip(path,path[1:]):duct=unite(duct,rod(p,q,1.04),rod((*p[:2],0),(*q[:2],0),1.04))
    x,y=polar(128,157)
    duct=unite(duct,rod((x,y,1.15),(x-2,y-13,1.15),1.06),box(x-3.1,y-14,-.2,x+1.1,y+.5,1.2))
    from commande import polywire,sleeve_path
    f=f-duct-polywire(sleeve_path()[8:],.97)
    # Positive sheath stop: a 1.0 mm wire slot retains the 1.5 mm sleeve.
    ferrule=box(13.15,120.65,0,14.27,123.8,2.65)
    ferrule=ferrule-rod((13.0,122.04,1.25),(14.8,122.42,1.25),.49)
    f=unite(f,ferrule)
    # LED cavities stop under the translucent inserts. Moving V passes over elongated light wells.
    for a in ANGLES:
        tools=unite(lens_cut,cyl(0,132.6,2.19,-.1,7.10))
        if a!=0:tools=unite(tools,silhouette.offset(.13).extrude(5).translate((0,0,6.52)))
        for x in (-9.0,9.0):
            tools=unite(tools,cyl(x,129,1.8,-.1,7.12))
        f=f-spin(tools,a)
    # Cable feeding to the socket in the base; open at six o'clock.
    f=f-box(-18,-144,-.1,18,-107.5,3.56)
    b=b-box(-18,-144,-4.75,18,-107.5,2)
    for a in SCREWS:
        x,y=polar(131.8,a)
        f=f-cyl(x,y,.84,-.15,4.60)
        b=b-cyl(x,y,1.15,-12,.2)-cyl(x,y,2.03,-12,-6.65)
    for sx in (-58,58):
        edge=-math.sqrt(139.5**2-sx**2)
        f=f-rod((sx,edge-2,2.40),(sx,edge+8,2.40),1.04)
    return dict(front=printable(f,'avant'),rear=printable(b,'arriere'),cover=printable(cover(),'cache'),
                fixed=printable(v,'V fixe'),mobile=printable(mobile,'mobile'),carriage=printable(carriage,'chariot'),lens=lens,pulley=printable(pulley,'poulie'))
