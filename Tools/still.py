"""Render a single full-scene still from the shot sequence using Cycles."""
from pathlib import Path
import sys,bpy,argparse
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('frame',type=int,choices=range(1,817),metavar='FRAME')
p.add_argument('out',type=Path)
p.add_argument('--samples',type=int,default=48)
p.add_argument('--width',type=int,default=1920)
args=p.parse_args()
bpy.ops.wm.open_mainfile(filepath=str(root/'Model_Y_Performance.blend'))
sc=bpy.context.scene
sc.frame_set(args.frame)
print(sc.name,sc.frame_current,sc.camera.name,flush=True)
sc.render.use_motion_blur=False
sc.render.use_persistent_data=False
sc.render.resolution_x=args.width
sc.render.resolution_y=2*round(args.width*804/3840)
sc.cycles.use_auto_tile=False
sc.cycles.samples=args.samples
sc.cycles.adaptive_min_samples=min(sc.cycles.adaptive_min_samples,args.samples)
sc.render.filepath=str(args.out.resolve())
bpy.ops.render.render(write_still=True,scene=sc.name)
