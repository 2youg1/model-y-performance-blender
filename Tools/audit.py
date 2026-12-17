"""Offline structural and control checks for a saved Model Y file.
Run with bpy. Does not save changes to the inspected Blender file.
"""
from pathlib import Path
import sys,os,json
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parents[1]

def get(seq,width,field,fmt=np.int32):
    a=np.empty((len(seq),width),dtype=fmt)
    seq.foreach_get(field,a.ravel())
    return a

def coords(ob):
    m=np.asarray(ob.matrix_world)
    v=get(ob.data.vertices,3,'co',np.float32)
    return (v@m[:3,:3].T+m[:3,3])*1000.

def audit(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    scene=bpy.context.scene
    model=next(c for c in scene.collection.children if c.name.startswith('MODEL Y'))
    root=scene.objects['MODEL Y  |  Master']
    deps=bpy.context.evaluated_depsgraph_get()
    meshes=[ob for ob in model.all_objects if ob.type=='MESH']
    errors=[]
    report={'file':path.name,'blender':bpy.app.version_string,'mesh_objects':len(meshes)}
    records=[]
    for original in (True,False):
        counts=dict(vertices=0,faces=0,closed_components=0,triangles=0,quads=0,zero_area=0,loose_edges=0,edges_with_more_than_two_faces=0)
        for item in meshes:
            ob=item if original else item.evaluated_get(deps)
            geo=ob.data
            v=get(geo.vertices,3,'co',np.float32).astype(np.float64)*1.e3
            if not np.isfinite(v).all() or not len(geo.polygons):
                errors.append('Invalid positions or empty object  '+ob.name)
                continue
            if not original:
                pos=coords(ob)
                records.append((ob.name,pos.min(0),pos.max(0)))
            sz=get(geo.polygons,1,'loop_total')
            lengths=np.bincount(get(geo.loops,1,'edge_index').ravel(),minlength=len(geo.edges))
            nz=int(np.count_nonzero(get(geo.polygons,1,'area',np.float32)<1.e-15))
            nl=int((lengths==0).sum());ne=int((lengths>2).sum())
            if nz or nl or ne:errors.append([ob.name,'faces under 1e-9 mm²',nz,'loose',nl,'over-subscribed',ne])
            counts['vertices']+=len(v);counts['faces']+=len(sz)
            counts['triangles']+=int((sz==3).sum());counts['quads']+=int((sz==4).sum())
            counts['zero_area']+=nz;counts['loose_edges']+=nl;counts['edges_with_more_than_two_faces']+=ne
            if (lengths==2).all():
                counts['closed_components']+=1
                geo.calc_loop_triangles()
                tr=get(geo.loop_triangles,3,'vertices')
                vol=0.
                for start in range(0,len(tr),131072):
                    pts=v[tr[start:start+131072]];vol+=np.einsum('ij,ij->',pts[:,0],np.cross(pts[:,1],pts[:,2]))/6.
                if vol<=0.:errors.append([ob.name,'signed volume',float(vol)])
        report['base' if original else 'evaluated']=counts
    def measure(a):
        lo=np.min([p[1] for p in a],0);hi=np.max([p[2] for p in a],0)
        return (hi-lo).round(3).tolist()
    report['envelope_mm']=measure(records)
    report['without_mirrors_mm']=measure([p for p in records if not any(n in p[0] for n in ('Mirror','Puddle'))])
    ys=report['without_mirrors_mm']
    for value,target in zip(ys,[4796.,1920.,1611.]):
        if abs(value-target)>5.:errors.append(['envelope',value,target])
    report['packed_images']=[i.name for i in bpy.data.images if i.packed_file]
    for i in bpy.data.images:
        if i.source=='FILE' and i.users and not i.packed_file:errors.append(['external image',i.name])
    if any(o.library for o in model.all_objects):errors.append('External dependency in model collection')
    def set_root(**values):
        for name,value in values.items():root[name]=float(value)
        root.update_tag();bpy.context.view_layer.update()
    wheels=sorted([x for x in model.all_objects if 'Roll   ·' in x.name],key=lambda x:x.name)
    if len(wheels)!=4:errors.append('Missing wheel axes')
    treads=[next(ob for ob in roll.children if 'tread blocks' in ob.name) for roll in wheels]
    poses=[]
    for d,t in ((0.,0.),(.237,-20.),(1.,18.),(2.4,24.),(84.33,0.)):
        set_root(**{'Travel m':d,'Steering deg':t})
        floors=[coords(x.evaluated_get(deps))[:,2] for x in treads]
        poses.append({'distance_m':d,'angle_deg':t,'min_z_mm':[round(float(p.min()),5) for p in floors],
                      'contact_vertices':[int((p<.33).sum()) for p in floors]})
        if any(not (-.08<p.min()<.35) or (p<.33).sum()<=50 for p in floors):errors.append(['ground contact',d,t])
    set_root(**{'Travel m':0.,'Steering deg':0.})
    report['wheel_tests']=poses
    joint=next(o for o in model.all_objects if o.name.startswith('Centre seat   /   hinge') and o.type=='EMPTY')
    def box(o):
        m=np.asarray(o.matrix_world);v=np.asarray(o.bound_box)@m[:3,:3].T+m[:3,3]
        return v.min(0),v.max(0)
    trees={}
    def tree(o):
        if o not in trees:
            ob=o.evaluated_get(deps);geo=ob.data;geo.calc_loop_triangles()
            trees[o]=BVHTree.FromPolygons(coords(ob),get(geo.loop_triangles,3,'vertices'),all_triangles=True)
        return trees[o]
    moving=[o for o in meshes if o.parent==joint]
    fixed=[o for o in meshes if o.parent!=joint and o.name.startswith(('Second row','Parcel','Luggage'))]
    collisions=[]
    report['rear_armrest_positions']=[0.,.17,.32,.47,.68,.82,1.]
    for f in report['rear_armrest_positions']:
        set_root(**{'Rear armrest':f})
        boxes={o:box(o) for o in moving+fixed}
        for a in moving:
            trees.pop(a,None)
            for b in fixed:
                if np.any(np.maximum(boxes[a][0],boxes[b][0])>np.minimum(boxes[a][1],boxes[b][1])):continue
                if tree(a).overlap(tree(b)):collisions.append([f,a.name,b.name])
    report['rear_armrest_intersections']=collisions
    errors+=collisions
    for ob in list(model.all_objects)+list(bpy.data.shape_keys):
        if not ob.animation_data:continue
        for curve in ob.animation_data.drivers:
            if not curve.driver.is_valid:errors.append(['driver',ob.name,curve.data_path])
    report['errors']=errors
    return report

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    source=Path(args[0]) if args else here/'Model_Y_Performance.blend'
    report=audit(source)
    data=json.dumps(report,ensure_ascii=False,indent=2)
    if len(args)>1:Path(args[1]).write_text(data+'\n',encoding='utf8')
    print(data)
    if report['errors']:raise SystemExit(1)
