"""Verify both packed projects, all camera frames and near-plane clearance.
This is a read-only inspection of the stationary vehicle and authored cut.
"""
from pathlib import Path
import bpy, numpy as np, sys
from mathutils.bvhtree import BVHTree
src=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(src/'Source'))
from Cinema.dolly import shots

def open_checked(name,n):
    bpy.ops.wm.open_mainfile(filepath=str(src/(name+'.blend')))
    assert not bpy.data.libraries, 'Linked .blend library needed'
    assert len(bpy.data.scenes)==n
    for s in bpy.data.scenes:
        assert s.camera and s.camera.name in s.objects and not s.camera.hide_render
    for im in bpy.data.images:
        if im.source in ('FILE','GENERATED'):
            assert im.packed_file and min(im.size)>0 and im.has_data, im.name
    for o in [*bpy.data.materials,*bpy.data.worlds,*bpy.data.node_groups]:
        tree=o if isinstance(o,bpy.types.NodeTree) else o.node_tree
        if not tree:continue
        for node in tree.nodes:
            if node.type in ('TEX_IMAGE','TEX_ENVIRONMENT'):assert node.image, (o.name,node.name)
    scene=bpy.context.scene
    for o in scene.objects:
        if o.type=='MESH' and o.visible_camera and not o.hide_render:
            assert o.material_slots and all(t.material for t in o.material_slots),o.name
    print(name, 'scenes',n,'textures and material assignments OK',flush=True)
    return scene

def track(sc):
    assert sc.name.startswith('02 ') and sc.render.fps/sc.render.fps_base==24
    assert (sc.frame_start,sc.frame_end,sc.frame_step)==(1,816,1)
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1920,1080,100)
    assert sorted(m.frame for m in sc.timeline_markers)==[s.first for s in shots]
    trajectory=[]
    for s in shots:
        cam=next(m.camera for m in sc.timeline_markers if m.frame==s.first)
        assert cam.name.startswith('FILM '+s.id+' ')
        deviations=[]
        for i in range(s.first,s.last+1):
            sc.frame_set(i)
            assert sc.camera==cam, (i,sc.camera.name)
            c=cam.data
            p,q,l,f,d=s.position(i)
            v=(q-p)/np.linalg.norm(q-p)
            r=np.cross(v,[0,0,1.]);r/=np.linalg.norm(r)
            origin=np.array(cam.matrix_world.translation)*1000
            m=np.asarray(cam.matrix_world)[:3,:3]
            delta=origin+np.array([2398.,0.,0.])-p
            target=(1000*d*v-delta)@m
            px=np.linalg.norm(target[:2])/(-target[2])*c.lens*sc.render.resolution_x/c.sensor_width
            assert np.linalg.norm(v+m[:,2])<1.e-5 and np.linalg.norm(r-m[:,0])<1.e-5,i
            assert c.dof.use_dof and abs(c.lens-l)<.001 and abs(c.dof.aperture_fstop-f)<.001,i
            assert abs(c.dof.focus_distance-d)<.0001 and c.clip_start<d<c.clip_end,i
            assert np.linalg.norm(delta)<.01 and abs(px)<.01,(i,px)
            cutoff=c.clip_start*1000*np.sqrt(1.+(c.sensor_width/(2*c.lens))**2*(1.+(1080/1920)**2))
            trajectory.append((i,origin,cutoff))
            deviations.append([np.linalg.norm(delta),px])
        print(s.id,s.first,s.last,'max mm, px at focus',np.max(deviations,axis=0).round(6),flush=True)
    assert [k for k,p,c in trajectory]==list(range(1,817))
    return trajectory

def bounds(o):
    m=np.asarray(o.matrix_world)
    v=np.asarray(o.bound_box)@m[:3,:3].T+m[:3,3]
    return np.array([v.min(axis=0),v.max(axis=0)])*1000

def tree(o):
    data=o.data
    m=np.asarray(o.matrix_world)
    v=np.empty((len(data.vertices),3),np.float32)
    data.vertices.foreach_get('co',v.ravel())
    v=(v@m[:3,:3].T+m[:3,3])*1000.
    data.calc_loop_triangles()
    ix=np.empty((len(data.loop_triangles),3),np.int32)
    data.loop_triangles.foreach_get('vertices',ix.ravel())
    return BVHTree.FromPolygons(v,ix,all_triangles=True)

def clearance(scene,path):
    deps=bpy.context.evaluated_depsgraph_get()
    model=next(c for c in scene.collection.children if c.name.startswith('MODEL Y'))
    parts=[o.evaluated_get(deps) for o in model.all_objects if o.type=='MESH' and not o.hide_render]
    boxes=np.asarray([bounds(o) for o in parts])
    assert np.isfinite(boxes).all()
    trees={}
    radius=max(130.,max(x[2] for x in path)+1.)
    best=(radius,'lower bound',None)
    for frame,pos,near in path:
        d2=np.sum(np.maximum(0.,np.maximum(boxes[:,0]-pos,pos-boxes[:,1]))**2,axis=1)
        for j in np.flatnonzero(d2<best[0]**2):
            if j not in trees:trees[j]=tree(parts[j])
            d=trees[j].find_nearest(pos,best[0])[3]
            if d is not None and d<best[0]:best=(d,parts[j].name,frame)
    aperture=max(x[2] for x in path)
    assert best[0]>aperture,(best,aperture)
    print('Camera clearance mm, object, frame',best,'max near corner radius mm',round(aperture,3))

def backdrop(scene):
    """Check the perimeter of the expanded gate against the actual studio backdrop."""
    o=next(o for o in scene.objects if o.name.startswith("Studio  /  seamless sweep Pavilion"))
    assert not o.hide_render and o.visible_camera
    mesh=o.data
    wall=BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],
        [tuple(p.vertices) for p in mesh.polygons])
    total=0
    for k in range(1,817):
        scene.frame_set(k)
        camera=scene.camera
        p=camera.matrix_world.translation
        r=camera.matrix_world.to_3x3()
        corners=camera.data.view_frame(scene=scene)
        for i,a in enumerate(corners):
            b=corners[(i+1)%4]
            for j in range(32):
                direction=r@a.lerp(b,j/32.)
                hit=wall.ray_cast(p,direction.normalized(),camera.data.clip_end)
                assert hit[0] is not None,(k,i,j)
                total+=1
    print('All perimeter ray tests hit the studio sweep:',total)

if __name__=='__main__':
    open_checked('Paint_Lab',2)
    scene=open_checked('Model_Y_Performance',3)
    path=track(scene)
    ids=[*bpy.data.objects,*bpy.data.shape_keys]+[o.node_tree for o in bpy.data.materials if o.node_tree]
    drivers=[(o.name,f) for o in ids if o.animation_data for f in o.animation_data.drivers]
    assert not [(n,f.data_path) for n,f in drivers if not f.driver.is_valid]
    clearance(scene,path)
    backdrop(scene)
    print('Checked',len(shots),'shots,',len(path),'frames,',len(drivers),'drivers')
