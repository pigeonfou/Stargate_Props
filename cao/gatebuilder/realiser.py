"""Construit les trois livraisons Gatebuilder depuis les STL originaux."""
import argparse
import csv
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from commande import hardware
from anneau import Kit, ring_parts, ANGLES
from socle import parts, references, LCD, PI, flat
from solides import *
from form4 import orient
from scipy.spatial.transform import Rotation
from step_solide import save

TITLE={'front':'Anneau_avant','rear':'Anneau_arriere','cover':'Cache_SG1','base':'Socle_rampe',
       'hatch':'Trappe_electronique','nose':'Palier_amovible','lens':'Feu_central','fixed':'V_fixe',
       'mobile':'V_mobile','carriage':'Chariot','pulley':'Poulie_renvoi'}

def assembled(p):
    items={TITLE[n]:v for n,v in p.items() if n not in ('lens','fixed')}
    for i,a in enumerate(ANGLES,1):
        items[f'Feu_{i:02}']=spin(p['lens'],a)
        if a:items[f'V_fixe_{i:02}']=spin(p['fixed'],a)
    items.update({'Gabarit_'+n:v for n,v in {**references(),**hardware()}.items()})
    return items

def vol_conflict(a,b):
    ba,bb=a.bounding_box(),b.bounding_box()
    if any(min(ba[i+3],bb[i+3])-max(ba[i],bb[i])<.0001 for i in range(3)):return 0.
    return max(0.,(a^b).volume())

def validate(p,scene):
    pairs=0;worst=0.
    def clear(a,b,label):
        nonlocal pairs,worst
        v=vol_conflict(a,b);pairs+=1;worst=max(worst,v)
        if v>.012:raise ValueError(f'Contact {label}: {v:.4f} mm3')
    for (n,a),(m,b) in combinations(scene.items(),2):clear(a,b,n+' / '+m)
    for d in np.linspace(0,5,21):
        for name in ('mobile','carriage'):
            s=p[name].translate((0,-d,0))
            for n in ('front','rear','lens','pulley','cover'):clear(s,p[n],f'course {d} {name} / {n}')
            for n,s2 in references().items():clear(s,s2,'course / '+n)
    for name,e in [('carte_LCD',flat(*LCD,100,55,-136.39,-126.4)),('Pi',flat(*PI,65,30,-136.39,-131.0))]:
        for n in ('front','rear','base','hatch'):clear(e,p[n],'composants '+name+' / '+n)
    for d in (1,3,7,12,25,48):
        fixed=p['front']
        # Rear trim + cover withdraw from the gate taken out of its base.
        clear(p['rear'].translate((0,0,-d)),fixed,'extraction dos')
        for n,e in references().items():
            if n in ('vitre','dalle'):
                clear(e.translate((0,0,-d)),fixed,'extraction LCD')
        for n in ('front','rear','cover','mobile'):
            clear(p[n].translate((0,d,0)),p['base'],'sortie du socle')
    return {'comparaisons':pairs,'max_intersection_mm3':round(worst,6),'course_mm':5,'positions_de_course':21}

def print_sections(p):
    for name in ('front','rear'):
        source=p[name]; z=2.65 if name=='front' else -3.2
        # Blind sockets on opposing mating faces, for 1.5 x 6 mm brass dowels.
        drills=[]
        for a in range(20,360,40):
            if a==180:continue
            for radius in (124.0,135.2):
                x,y=polar(radius,a);v=np.array([math.cos(math.radians(a)),-math.sin(math.radians(a)),0])
                center=np.array([x,y,z]);drills.append(rod(center-3.20*v,center+3.20*v,.84))
        source=source-unite(*drills)
        for i,a in enumerate(ANGLES,1):
            yield f'{TITLE[name]}_{i:02}',printable(source^sector(a-20,a+20),name+str(i)),1
    for i in range(3):
        a=-20+i*120
        yield f'Cache_SG1_{i+1}',printable(p['cover']^sector(a,a+120),'cache secteur'),1
    for key in ('base','hatch'):
        s=p[key]; zsplit=25 if key=='base' else 8
        # Stagger the seam by 4 mm so the adjoining parts register during gluing.
        left=unite(box(-220,-210,-100,0,170,170),box(-1,-210,-5,4,170,28))
        back=unite(box(-220,-210,-100,220,170,zsplit),box(-85,-210,zsplit-1,-65,170,zsplit+4),
                   box(65,-210,zsplit-1,85,170,zsplit+4))
        for i,side in enumerate((s^left,s-left)):
            for j,part in enumerate((side^back,side-back)):
                label=f'{TITLE[key]}_{("G","D")[i]}_{("AR","AV")[j]}'
                yield label,printable(part,label),1
    for key in ('fixed','lens','mobile','carriage','pulley','nose'):
        yield TITLE[key],p[key],{'fixed':8,'lens':9}.get(key,1)

def write_pair(path,items):
    ts=list(items)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.with_suffix('.stl').write_bytes(stl_bytes(np.concatenate([t for _,t in ts])))
    save(path.with_suffix('.step'),ts)

def build(inputs,out):
    out.mkdir(parents=True,exist_ok=True)
    p=ring_parts(Kit(inputs));p.update(parts())
    scene=assembled(p)
    report=validate(p,scene)
    print('Contrôles mécaniques',report,flush=True)
    form=out/'01_Form4';form.mkdir(exist_ok=True)
    with (form/'Nomenclature.csv').open('w',newline='',encoding='utf-8-sig') as file:
        csvout=csv.writer(file,delimiter=';');csvout.writerow(['Piece','Quantite','X_mm','Y_mm','Z_mm'])
        for name,s,qty in print_sections(p):
            if name.startswith(('Socle','Trappe','Palier')):s=s.rotate((-90,0,0))
            if name.startswith(('Cache','Anneau_arriere')):s=s.rotate((0,180,0))
            _,angles,_=orient(stl_bytes(triangles(s)),name)
            rot=(Rotation.from_euler('z',angles[3],degrees=True) *
                 Rotation.from_euler('xzy',angles[:3],degrees=True)).as_matrix()
            posed=s.transform(np.column_stack((rot,[0.,0.,0.])))
            x,y,z,X,Y,Z=posed.bounding_box()
            t=triangles(posed.translate((-(x+X)/2,-(y+Y)/2,-z)))
            dims=np.ptp(t.reshape(-1,3),axis=0)
            if np.any(dims>[184,109,190]):raise ValueError(name)
            write_pair(form/name,[(name,t)])
            csvout.writerow([name,qty,*[round(d,2) for d in dims]])
            print(name,qty,dims.round(1),flush=True)
    together=out/'02_Assemble'; full=out/'03_Full'
    ts={name:triangles(s) for name,s in scene.items()}
    write_pair(together/'Porte_SG1_assemblee',ts.items())
    # Individually identifiable commercial parts; the preview uses the same solids.
    for n,t in ts.items():
        if n.startswith('Gabarit_'):write_pair(together/'Gabarits'/n,[(n,t)])
    # Cache and rear ring meet on a concentric lap joint. Make it one printable solid.
    combined=printable(unite(p['rear'],p['cover'],tube(104.1,106.45,-6.53,-6.47)),'dos complet')
    for n in ('front','base','hatch','nose','mobile','carriage','pulley','fixed','lens'):
        name=TITLE[n];write_pair(full/name,[(name,triangles(p[n]))])
    write_pair(full/'Dos_avec_cache',[('Dos_avec_cache',triangles(combined))])
    (out/'controle.json').write_text(json.dumps(report,indent=2))
    print('Terminé',flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('originaux',type=Path);cli.add_argument('sortie',type=Path)
    opt=cli.parse_args();build(opt.originaux,opt.sortie)
