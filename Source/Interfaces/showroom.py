"""Create the vehicle graphic for the parked-car display from a generated Blender vehicle.
Deliverable textures are pre-baked, so a normal build has no image dependency cycle."""
import os,sys
from pathlib import Path
d=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(d))
from studio import *
import stages
scfile=os.environ.get('Y_OUT',str(DEST/'Model_Y_Performance.blend'))
bpy.ops.wm.open_mainfile(filepath=scfile)
sc=sorted(bpy.data.scenes,key=lambda i:i.name)[0]
G.scene=sc;G.car=next(g for g in sc.collection.children if g.name.startswith('MODEL Y'))
for c in list(sc.collection.children):
    if 'STAGE' in c.name:sc.collection.children.unlink(c)
G.cams={}
col=stages.setup(sc,7,1.18)
for o in col.objects:
    if o.name.startswith('Studio'):o.hide_render=True
cam=camera('Onboard','Park',[-4018,6470,3143],[2240,0,692],56.75,shift=(0,0.))
sc.camera=cam
sc.render.resolution_x=int(os.getenv('WIDTH','1436'));sc.render.resolution_y=round(sc.render.resolution_x*.61)
sc.cycles.samples=int(os.getenv('N','32'));sc.cycles.adaptive_min_samples=5;sc.cycles.adaptive_threshold=.028
sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='8'
sc.render.film_transparent=True
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.look='None';sc.view_settings.exposure=-.12
out=Path(os.getenv('PROOFDIR',str(d.parent/'_work')))
out.mkdir(parents=True,exist_ok=True)
sc.render.filepath=str(out/'park.png')
bpy.ops.render.render(write_still=True,scene=sc.name)
