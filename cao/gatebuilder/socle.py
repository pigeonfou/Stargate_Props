"""Socle à embase chanfreinée 300 x 180, seize marches, trappe par-dessous."""
from solides import *

DESK=-149.
FASTEN=[(x,z) for x in (-117,-61,61,117) for z in (-40,74)]+[(-119,12),(119,12),(-20,-40),(20,-40)]
LCD=(-54,41.5)
PI=(43,-28.5)
SERVO=(73,29)

def upright(x,z,r,low,high,n=32):
    return rod((x,low,z),(x,high,z),r,n)
def flat(x,z,width,depth,lo,hi):
    return box(x-width/2,lo,z-depth/2,x+width/2,hi,z+depth/2)
def rect(w,d,ch,zc):
    return [(x,z+zc) for x,z in [(-w/2+ch,-d/2),(w/2-ch,-d/2),(w/2,-d/2+ch),(w/2,d/2-ch),
                                   (w/2-ch,d/2),(-w/2+ch,d/2),(-w/2,d/2-ch),(-w/2,-d/2+ch)]]
def upright_prism(pts,lo,hi):
    return prism([(x,-z) for x,z in pts],lo,hi).rotate((-90,0,0))
def slab(w,d,w2,d2,lo,hi):
    a=upright_prism(rect(w,d,11,33),lo,lo+.012)
    b=upright_prism(rect(w2,d2,11,33),hi-.012,hi)
    return M.batch_hull([a,b])
def wedge(x0,x1,z0,z1,h0,h1,lo):
    p=[(z0,lo),(z1,lo),(z1,h1),(z0,h0)]
    # polygon (depth,height) -> world (X,height,depth).
    return prism([(-z,y) for z,y in p],x0,x1).rotate((0,90,0))
def slots_x(x,z,span,r,low,high):
    return M.batch_hull([upright(x+dx,z,r,low,high) for dx in (-span/2,span/2)])
def bosses(coords,r,lo,hi):
    return unite(*(upright(x,z,r,lo,hi) for x,z in coords))
def hatch_outline(grow,lo,hi):
    return upright_prism(rect(248+2*grow,122+2*grow,5,17),lo,hi)
def parts():
    # Coordinates of the original display base, including its stepped profile and staircase.
    levels=[(283,163,286,165,0,2),(300,180,298,178,2,8),(297,177,280,161,8,26),
            (279,159,279,159,26,27),(279,159,262,142,27,40)]
    exterior=unite(*(slab(w,d,w2,d2,DESK+lo-.025,DESK+hi) for w,d,w2,d2,lo,hi in levels))
    exterior=exterior-box(-46.5,DESK-1,21,46.5,DESK+50,130)
    ramp=wedge(-46.8,46.8,22,123,DESK+49,DESK+7,DESK+2.25)
    for x in (-46.8,41.0):
        ramp=unite(ramp,wedge(x,x+5.8,22,123,DESK+52,DESK+9,DESK+2.2))
    for k in range(16):
        depth=121-k*5.95; height=DESK+7+(123-depth)*42/99+1.6
        ramp=unite(ramp,box(-40.8,height-4,depth-5.9,40.8,height,depth))
    # Landing shoulders at Y=-100 hide both bottom chevrons. The collar is removable from above.
    upper=upright_prism(rect(208,48,8,0),DESK+35,-100)
    exterior=unite(exterior,ramp,upper)
    void=exterior.translate((0,-DESK,-33)).scale((.962,.92,.95)).translate((0,DESK-1.6,33))
    body=exterior-void
    # The closed inner end of the ramp offset is a blind partition; open it for the board.
    body=body-box(-44.77,-129.04,21.98,44.77,-118.35,22.58)
    body=unite(body,hatch_outline(2.4,DESK+1.85,DESK+5.5))
    # The full case has a contiguous floor around the service hatch.
    floor=upright_prism(rect(296,176,11,33),DESK+1.95,DESK+4.8)
    body=unite(body,floor,slab(283,163,286,165,DESK,DESK+2.10))
    body=body-hatch_outline(-1.85,DESK-3,DESK+20)-hatch_outline(.23,DESK-3,DESK+4.55)
    hatch=hatch_outline(0,DESK+1.95,DESK+4.50)
    for x,z in FASTEN:
        post=upright(x,z,3.8,DESK+4.53,DESK+10.2)
        # Web to the adjoining perimeter, also for pairs of screw posts between panels.
        near=(-44.8 if z==-40 else 78.9 if z==74 else z)
        web=flat(x if near!=z else math.copysign(122,x),(z+near)/2,
                 6 if near!=z else 12,abs(near-z)+4,DESK+4.55,DESK+9.0)
        body=unite(body,post,web)-upright(x,z,.83,DESK+3.0,DESK+9.0)
        hatch=hatch-upright(x,z,1.15,DESK+1.0,DESK+5.1)-upright(x,z,2.1,DESK+1.2,DESK+3.18)
    # A full-depth curved saddle accepts the gate from above, separately from the FPC passage.
    saddle=unite(box(-103,-137,-13,103,-101,14),
                 box(-56,-139,-9,56,-121,11))
    body=unite(body,saddle)-disk(140.16,-11.10,11.10)
    body=body-box(-18.5,-142,-5.30,18.5,-125,4.0)
    # Relieve the underside, leaving the two load-bearing lands at the screw positions.
    body=body-box(-104,-142,-13.1,-58,-132,14.1)-box(58,-142,-13.1,104,-132,14.1)
    body=body-box(-42,-142,-13.1,42,-134,14.1)
    for x in (-58,58):
        low=-math.sqrt(140.16**2-x*x)
        body=body-upright(x,2.4,1.35,-144,low+1)-upright(x,2.4,2.5,-145,low-3.1)
    body=body-box(45.0,-138,-.5,53.0,-122,3.8)-box(44,-139,.5,53,-132,16.0)
    # Mini-HDMI is internal. Rear access for power/audio leads with strain relief.
    body=body-box(50,-140,-65,84,-128,-33)
    # Vented side panels, through the side skin; LCD and Pi remain serviceable.
    for sign in (-1,1):
        for z in (4,10,16,22,28,34):
            body=body-box(128 if sign>0 else -153,-136,z,153 if sign>0 else -128,-130,z+2)
    # Clear the removable landing, then drill two concealed pin sockets into its front sill.
    body=body-box(-42.25,-105.4,10.95,42.25,-98.8,23.5)
    nose=box(-41.95,-103.7,11.35,41.95,-100,23.15)
    tongue=box(-41.95,-103.70,4.00,41.95,-100,11.45)^disk(103.30,3.9,11.7)
    nose=unite(nose,tongue)
    for x in (-29,29):
        nose=unite(nose,upright(x,19.5,1.48,-107.5,-103.65))
        body=unite(body,upright(x,19.5,3.4,-110,-105.4))-upright(x,19.5,1.68,-108,-104)
    # Screw-adjustable controller and standard Pi mounts on the detachable hatch.
    lx,lz=LCD
    for dx in (-42.75,42.75):
        for dz in (-24.5,24.5):
            x,z=lx+dx,lz+dz
            hatch=unite(hatch,flat(x,z,11,8,DESK+4.45,-138))
            hatch=hatch-slots_x(x,z,4,1.35,DESK+1,-137.7)-slots_x(x,z,4,2.68,DESK+1,DESK+4.0)
    px,pz=PI
    for dx in (-29,29):
        for dz in (-11.5,11.5):
            x,z=px+dx,pz+dz
            body=body-upright(x,z,3.16,DESK+1.88,-137.7)
            hatch=unite(hatch,upright(x,z,2.9,DESK+4.45,-138))-upright(x,z,.95,-143,-137)
    sx,sz=SERVO
    for dx in (-14.3,14.3):
        x=sx+dx
        hatch=unite(hatch,flat(x,sz,5.1,10,DESK+4.45,-127.6))
        hatch=hatch-upright(x,sz,.86,-134,-126)
    # Slotted sheath clamp and lower barrel seat for the remote servo.
    clamp=flat(49,21,9,7,DESK+4.45,-116.05)
    bore=rod((43,-117.8,21),(55,-117.8,21),.93)
    hatch=unite(hatch,clamp-bore-box(43,-117.8,20.62,55,-115,21.38))
    from commande import polywire,sleeve_path
    body=body-polywire(sleeve_path()[:12],1.22)
    return dict(base=printable(body,'socle'),hatch=printable(hatch,'trappe'),nose=printable(nose,'palier'))

def references():
    # Envelopes only. The LCD assembly is seated 0.4 mm behind the front shoulder.
    glass=disk(120.58,2.10,3.50)
    active=disk(104.005,3.50,3.54)
    lcd=disk(112.10,-1.80,2.10)
    controller=flat(*LCD,100,55,-138,-136.4)
    pi=flat(*PI,65,30,-138,-136.4)
    for dx in (-29,29):
        for dz in (-11.5,11.5):pi=pi-upright(PI[0]+dx,PI[1]+dz,1.375,-139,-136)
    for dx in (-42.75,42.75):
        for dz in (-24.5,24.5):controller=controller-upright(LCD[0]+dx,LCD[1]+dz,1.4,-139,-136)
    sx,sz=SERVO
    servo=flat(sx,sz,22.8,11.6,-144.3,-120.3)
    for x in (sx-14.3,sx+14.3):servo=unite(servo,flat(x,sz,6.6,11.6,-127.60,-125.80))-upright(x,sz,1.2,-128,-125)
    return dict(vitre=glass,zone_active=active,dalle=lcd,carte_LCD=controller,Pi_Zero_2=pi,servo_HS55=servo)
