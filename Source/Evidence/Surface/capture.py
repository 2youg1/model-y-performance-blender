"""Offline capture in a transient scene. The source .blend is never overwritten."""
import os,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from studio import *
file=Path(sys.argv[1]);d=Path(sys.argv[2]).resolve();name=sys.argv[3]
(d/'field').mkdir(exist_ok=True,parents=True)
cal=json.loads(Path(__file__).with_name('Cameras.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(file.resolve()))
sc=next(s for s in bpy.data.scenes if s.name.startswith('01 '));bpy.context.window.scene=sc;G.scene=sc;G.car=next(g for g in sc.collection.children if g.name.startswith('MODEL Y'));G.group=sc.collection
for ch in list(sc.collection.children):
    if ch!=G.car:sc.collection.children.unlink(ch)
sc.world=None
sc.render.engine="CYCLES"
vs=sc.view_layers[0]
vs.use_pass_normal=True;vs.use_pass_material_index=True;vs.use_pass_position=True
for i,mt in enumerate(bpy.data.materials):
    mt.pass_index=i+1
    if not mt.use_nodes:continue
    nt=mt.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial')
    s=nt.nodes.new('ShaderNodeEmission');s.inputs[0].default_value=(.1,.1,.1,1.)
    nt.links.new(s.outputs[0],out.inputs[0])
(d/'field'/(name+'-materials.json')).write_text(json.dumps({m.name:m.pass_index for m in bpy.data.materials}))
sc.render.use_persistent_data=True
sc.cycles.use_denoising=False;sc.cycles.max_bounces=0;sc.cycles.samples=1;sc.cycles.use_adaptive_sampling=False
sc.render.resolution_x=1180;sc.render.resolution_y=520
sc.render.resolution_percentage=int(os.environ.get('RAYS','200'))
sc.cycles.filter_width=.012
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.render.image_settings.color_depth='32'
sc.render.image_settings.exr_codec='ZIP'
G.cams={};pose=np.asarray(cal['wide'])
for i in [1,0,2,17,15]:
    if i<3:
        az,ele,dist,cx,cz,f,dx,dy=pose[i]
        at=V(cx,0,cz)
        eye=at-V(cos(az)*cos(ele),sin(az)*cos(ele),-sin(ele))*dist
        c=camera('m'+str(i),'Fit',eye,at,f*36./1180.,shift=(-dx/1180.,(20.+dy)/1180))
        sc.render.resolution_x=1180;sc.render.resolution_y=520
    else:
        loc=cal['local'][str(i)]
        sc.render.resolution_x=loc['width'];sc.render.resolution_y=loc['height']
        cc=loc['camera']
        c=camera('m'+str(i),'Fit',cc['p'],cc['at'],cc['lens'],shift=cc['shift'])
        c.rotation_mode='QUATERNION'
        from mathutils import Quaternion
        c.rotation_quaternion=c.rotation_quaternion@Quaternion(Vector((0,0,1)),loc['roll'])
    sc.camera=c
    sc.render.filepath=str(d/'field'/(name+'norm%d.exr'%i))
    bpy.ops.render.render(write_still=True,scene=sc.name)
