"""Chemin du câble, palonnier et ressort, en position de repos. Gabarits achetés."""
from solides import *
from socle import upright

def polywire(points,r):
    pts=[np.asarray(p,dtype=float) for p in points]
    return unite(*(rod(a,b,r,12) for a,b in zip(pts,pts[1:])),
                 *(M.sphere(r,12).translate(p) for p in pts[1:-1]))

def sleeve_path():
    # Normalised routing, with enough slack in the base to release the bottom hatch.
    # The upper run follows the machined trench; the sleeve stops at both ends.
    guide=[(53.3,-117.8,21),(43.0,-117.8,21),(38.0,-120.0,21.5),(35.5,-124.2,22.0),
           (36.2,-129.4,21.6),(39.1,-133.7,20.1),(43.4,-135.4,17.0),(47.0,-135.5,12.0),
           (48.2,-134.5,6.6),(48.15,-131.6,1.3)]
    x,y=polar(128,157)
    guide.extend([(x-2,y-13,1.15),(*polar(128,157),1.25)])
    guide.extend([(*polar(128,a),1.25) for a in range(156,12,-2)])
    guide.extend([(*polar(128,13),1.25),(18,123.20,1.25),(14.6,122.40,1.25)])
    return guide

def hardware():
    guide=sleeve_path()
    sleeve=polywire(guide,.74)
    # Wire exits the sheath tangentially and wraps under the freely rotating idler.
    high=[guide[-1],(12.8,121.98,1.32),(5.5,121.78,1.40)]
    for a in range(-95,-181,-5):
        high.append((5.5+3.67*math.cos(math.radians(a)),125.45+3.67*math.sin(math.radians(a)),1.40))
    high.extend([(1.83,131.2,1.4),(1.85,133.65,1.4)])
    wire=polywire(high,.16)
    # The servo manufacturer supplies the splined horn. Use a hole at 8 mm radius.
    axis=(67.5,29.0); anchor=(67.5,21.0)
    hub=upright(*axis,2.7,-120.30,-116.75)
    arm=M.batch_hull([upright(*axis,2.35,-118.4,-117.1),upright(*anchor,1.4,-118.4,-117.1)])
    horn=unite(hub,arm)-upright(*anchor,.48,-118.7,-116.9)
    lower=polywire([guide[0],(63,-117.8,21),(64.5,-118.80,21),(67.5,-118.85,21),(67.5,-117.8,21)],.16)
    # Loops on the two posts, helix between them.
    x=-4.2; y0=131.35;y1=137.38;z=1.36
    rings=[tube(.83,1.10,z-.14,z+.14).translate((x,y,0)) for y in (y0,y1)]
    points=[(x+.76*math.cos(t),y0+.93+(y1-y0-1.86)*t/(12*math.pi),z+.76*math.sin(t))
            for t in np.linspace(0,12*math.pi,109)]
    spring=unite(*rings,polywire(points,.14),
                 polywire([(x,y0+.95,z),points[0]],.14),polywire([points[-1],(x,y1-.95,z)],.14))
    return {'Palonnier_8mm':horn,'Gaine_Bowden':sleeve,'Cable_cote_poulie':wire,'Cable_cote_servo':lower,'Ressort_rappel':spring}
