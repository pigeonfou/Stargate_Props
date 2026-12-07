"""Châssis de la porte SG-1. CadQuery 2.7. Unités : mm ; Z augmente vers le dos."""
from dataclasses import dataclass
from math import cos, sin, radians, sqrt
from pathlib import Path
import argparse
import cadquery as cq

HERE = Path(__file__).resolve().parent
RIM = 140.0
GLASS_D = 241.16
POCKET_D = 243.0
WINDOW_D = 207.0
LIP = 2.4
DECK = 14.0
ROOF = 36.0
LID_TOP = 38.8
PCB_X = -4.0
PCB_Y = -63.8
PCB_W = 55.0
PCB_H = 100.0
CLIP_ANGLES = (42, 136, 218, 321)
LID_ANGLES = tuple(q + offset for q in range(0, 360, 90) for offset in (23, 67))

def polar(r, a):
    return r * cos(radians(a)), r * sin(radians(a))

def disk(x, y, r, bottom, height):
    return cq.Solid.makeCylinder(r, height, cq.Vector(x,y,bottom))

def box(x, y, z, w, h, d):
    return cq.Solid.makeBox(w, h, d, cq.Vector(x,y,z))

def sector(inner, outer, a, b, bottom, height):
    mid = (a+b)/2
    return (cq.Workplane("XY", origin=(0,0,bottom))
            .moveTo(*polar(inner,a)).lineTo(*polar(outer,a))
            .threePointArc(polar(outer,mid),polar(outer,b)).lineTo(*polar(inner,b))
            .threePointArc(polar(inner,mid),polar(inner,a)).close().extrude(height).val())

def angular_holes(radius, angles):
    return [polar(radius, a) for a in angles]

def arm_anchors():
    return [(sgn*sqrt(130**2-y**2),y) for sgn in (-1,1) for y in (-21,-106.5)]

def upright_bore(x,z,y0,depth,r):
    return cq.Solid.makeCylinder(r,depth,cq.Vector(x,y0,z),cq.Vector(0,1,0))

@dataclass
class Part:
    name: str
    solid: cq.Shape
    pose: str = "flat"
    group: str = "chassis"
    def bed(self):
        shape = self.solid
        if self.pose == "lid":
            shape = shape.rotate((0,0,0),(1,0,0),180)
        elif self.pose == "foot":
            shape = shape.rotate((0,0,0),(1,0,0),90)
        b = shape.BoundingBox()
        return shape.translate((-b.xmin,-b.ymin,-b.zmin))

def carrier(q):
    ang = q*90
    plate = sector(WINDOW_D/2,RIM,ang,ang+90,0,LIP)
    wall = sector(POCKET_D/2,RIM,ang,ang+90,LIP,DECK-LIP)
    shape = plate.fuse(wall)
    anchors = (angular_holes(131,LID_ANGLES) + angular_holes(130,CLIP_ANGLES)
               + angular_holes(129,[j+a for j in range(0,360,90) for a in (-4,4)])
               + arm_anchors())
    for x,y in anchors:
        shape = shape.cut(disk(x,y,1.3,4,DECK-4+.2))
    for sign in (-1,1):
        for x in (49,62):
            # Blind radial pilot, ten millimetres deep from the actual outer arc.
            outer_y = -sqrt(RIM**2-x**2)
            shape = shape.cut(upright_bore(sign*x,8,-144,outer_y+10+144,1.3))
    return Part(f"01_chassis_Q{q+1}",shape.clean())

def splice(a):
    s = sector(123.3,135,a-5.7,a+5.7,DECK,3)
    for x,y in angular_holes(129,[a-4,a+4]):
        s = s.cut(disk(x,y,1.7,DECK-.1,3.2))
    return Part("02_eclisse",s.clean())

def clip(a):
    shape = (cq.Workplane("XY",origin=(0,0,DECK)).moveTo(123,0)
             .slot2D(23,9).extrude(3.2).val())
    shape = shape.cut(disk(130,0,1.7,DECK-.1,3.4))
    return Part("03_bride_vitre",shape.rotate((0,0,0),(0,0,1),a).clean())

def capsule(p1,p2,width,z,h):
    from math import atan2,degrees,dist
    centre = tuple((a+b)/2 for a,b in zip(p1,p2))
    angle = degrees(atan2(p2[1]-p1[1],p2[0]-p1[0]))
    return (cq.Workplane("XY",origin=(*centre,z)).slot2D(dist(p1,p2)+width,width,angle)
            .extrude(h).val())

def arm(sign):
    starts = [(sign*sqrt(130**2-y**2),y) for y in (-21,-106.5)]
    ends = [(PCB_X+sign*24.5,y) for y in (-21,-106.5)]
    z=DECK; thickness=3.6
    ribs = [capsule(a,b,13,z,thickness) for a,b in zip(starts,ends)]
    outer_spine = PCB_X+sign*40
    shape = ribs[0].fuse(ribs[1],capsule((outer_spine,-21),(outer_spine,-106.5),9,z,thickness))
    for x,y in starts:
        shape=shape.cut(disk(x,y,1.7,z-.1,thickness+.2))
    for x,y in ends:
        shape=shape.cut(capsule((x-3.1,y),(x+3.1,y),5,z-.1,thickness+.2))
    return Part("04_support_carte_"+("D" if sign==1 else "G"),shape.clean())

def cover(q):
    a=q*90
    skin=(cq.Workplane("XY",origin=(0,0,ROOF)).moveTo(0,0)
          .lineTo(*polar(139.5,a)).threePointArc(polar(139.5,a+45),polar(139.5,a+90))
          .close().extrude(LID_TOP-ROOF).val())
    wall=sector(136.7,139.5,a,a+90,DECK,ROOF-DECK)
    s=skin.fuse(wall)
    for x,y in angular_holes(131,[a+23,a+67]):
        # A sleeve braces the long M3 screw and lands directly on the chassis.
        s = s.fuse(disk(x,y,3.8,DECK,ROOF-DECK))
        s = s.cut(disk(x,y,1.7,DECK-.1,LID_TOP-DECK+.2))
    # Open at the seam so existing cable plugs can be laid in from the rear.
    s=s.cut(box(-26,-142,DECK-.1,52,21,20.1))
    for y in (45,54,63,-54,-63):
        for sign in (-1,1):
            s=s.cut(capsule((sign*34,y),(sign*67,y),3.2,ROOF-.1,4))
    return Part(f"05_capot_Q{q+1}",s.clean(),"lid")

def foot(sign):
    # The radial cut forms a saddle under the circular carrier.
    start=41 if sign==1 else -71
    s=box(start,-140,-8,30,26,44).cut(disk(0,0,140.20,-9,46))
    for x in (49,62):
        s=s.cut(upright_bore(sign*x,8,-140.1,26.2,1.7))
        s=s.cut(upright_bore(sign*x,8,-140.1,3,3.4))
    for z in (-3,30):
        s=s.cut(upright_bore(sign*57,z,-140.1,8.0,1.3))
    return Part("06_berceau_"+("D" if sign==1 else "G"),s.clean(),"foot")

def parts():
    return ([carrier(q) for q in range(4)] + [splice(a) for a in range(0,360,90)]
            + [clip(a) for a in CLIP_ANGLES] + [arm(s) for s in (-1,1)]
            + [cover(q) for q in range(4)] + [foot(s) for s in (-1,1)])

def envelopes():
    # Simple checking volumes. Board underside on 4 mm insulated spacers.
    return {"vitre":disk(0,0,GLASS_D/2,LIP+.5,1.4),
            "dalle_enveloppe":disk(0,0,112.1,LIP+.5+1.4,6.4),
            "carte":box(PCB_X-PCB_W/2,PCB_Y-PCB_H/2,21.6,PCB_W,PCB_H,1.6),
            "composants_reserve":box(PCB_X-PCB_W/2,PCB_Y-PCB_H/2,23.2,PCB_W,PCB_H,10),
            "nappe_reserve":box(-20,-16,11,40,107,2.4),
            "fiches_reserve":box(-24,-144,18,44,31,15)}

def export(folder):
    folder.mkdir(parents=True,exist_ok=True)
    items=parts()
    unique={p.name:p for p in items}
    for p in unique.values():
        assert p.solid.isValid() and len(p.solid.Solids())==1, p.name
        cq.exporters.export(p.bed(),str(folder/(p.name+".stl")),tolerance=.035,angularTolerance=.12)
    assy=cq.Assembly(name="Porte_SG1_ecran")
    for i,p in enumerate(items):
        assy.add(p.solid,name=f"{p.name}_{i}",color=cq.Color(.27,.34,.37))
    for name,vol in envelopes().items():
        assy.add(vol,name="GABARIT_"+name,color=cq.Color(.15,.55,.72,.4))
    assy.save(str(folder/"Chassis_et_enveloppes.step"))
    return items

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("sortie",type=Path)
    export(ap.parse_args().sortie)
