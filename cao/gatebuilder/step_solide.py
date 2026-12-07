"""ISO 10303-21. Each part is a FACETED_BREP with an oriented CLOSED_SHELL.
The assembly groups named solids in their installed positions, in millimetres.
"""
import numpy as np

def save(path,items):
    with open(path,'w',encoding='ascii',newline='\n') as out:
        out.write("""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('Stargate Props - solid models in mm'),'2;1');
FILE_NAME('Stargate','2026-12-08T00:00:00',('Stargate Props'),('Stargate Props'),'STP','Stargate Props','');
FILE_SCHEMA(('AUTOMOTIVE_DESIGN'));
ENDSEC;
DATA;
""")
        count=0
        def entity(s):
            nonlocal count
            count+=1;out.write(f"#{count}={s};\n");return count
        def refs(ids):
            return ','.join('#'+str(n) for n in ids)
        app=entity("APPLICATION_CONTEXT('automotive design')")
        entity(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{app})")
        pc=entity(f"PRODUCT_CONTEXT('',#{app},'mechanical')")
        prod=entity(f"PRODUCT('Stargate','Stargate','',(#{pc}))")
        form=entity(f"PRODUCT_DEFINITION_FORMATION('','',#{prod})")
        dc=entity(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{app},'design')")
        definition=entity(f"PRODUCT_DEFINITION('design','',#{form},#{dc})")
        shape=entity(f"PRODUCT_DEFINITION_SHAPE('','',#{definition})")
        lu=entity("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))")
        au=entity("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
        su=entity("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
        tol=entity(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-6),#{lu},'distance_accuracy_value','')")
        ctx=entity(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{tol})) GLOBAL_UNIT_ASSIGNED_CONTEXT((#{lu},#{au},#{su})) REPRESENTATION_CONTEXT('','3D'))")
        solids=[]
        for name,tris in items:
            vertices,idx=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
            start=count+1
            for x,y,z in vertices:entity(f"CARTESIAN_POINT('',({x:.9f},{y:.9f},{z:.9f}))")
            faces=[]
            normals=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
            normals/=np.linalg.norm(normals,axis=1)[:,None]
            offsets=np.einsum('ij,ij->i',normals,tris[:,0])
            keys=np.column_stack((normals.round(9),offsets.round(8)))
            _,indices,plane_idx=np.unique(keys,axis=0,return_index=True,return_inverse=True)
            plane_normals=normals[indices]
            helper=np.zeros_like(plane_normals)
            helper[:,0]=np.abs(plane_normals[:,0])<.8
            helper[:,1]=1-helper[:,0]
            refs_v=np.cross(plane_normals,helper)
            refs_v/=np.linalg.norm(refs_v,axis=1)[:,None]
            faces_idx=idx.reshape(-1,3)+start
            planes=[]
            for j,normal,ref_dir in zip(indices,plane_normals,refs_v):
                direction=entity("DIRECTION('',("+','.join(f'{v:.12f}' for v in normal)+"))")
                rd=entity("DIRECTION('',("+','.join(f'{v:.12f}' for v in ref_dir)+"))")
                axis=entity(f"AXIS2_PLACEMENT_3D('',#{faces_idx[j,0]},#{direction},#{rd})")
                planes.append(entity(f"PLANE('',#{axis})"))
            for (a,b,c),pn in zip(faces_idx,plane_idx):
                loop=entity(f"POLY_LOOP('',(#{a},#{b},#{c}))")
                bound=entity(f"FACE_OUTER_BOUND('',#{loop},.T.)")
                faces.append(entity(f"FACE_SURFACE('',(#{bound}),#{planes[pn]},.T.)"))
            shell=entity("CLOSED_SHELL('',("+refs(faces)+"))")
            solids.append(entity(f"FACETED_BREP('{name}',#{shell})"))
        rep=entity("FACETED_BREP_SHAPE_REPRESENTATION('',("+refs(solids)+f"),#{ctx})")
        entity(f"SHAPE_DEFINITION_REPRESENTATION(#{shape},#{rep})")
        out.write("ENDSEC;\nEND-ISO-10303-21;\n")
