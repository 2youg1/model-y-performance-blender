"""Batch proofing tool. For use with the Blender Python module."""
import os,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from form import *
def render(sc,cam,out,width,samples,factor=16/9):
    sc.camera=cam;sc.cycles.samples=samples
    sc.render.resolution_x=width;sc.render.resolution_y=round(width/factor);sc.render.resolution_percentage=100
    sc.cycles.adaptive_min_samples=min(8,max(2,int(samples/4)))
    sc.cycles.adaptive_threshold=float(os.environ.get('Y_THRESHOLD','.031'))
    sc.cycles.use_denoising=True
    sc.render.image_settings.color_depth='8' if width<1600 else '16'
    sc.render.filepath=str(out)
    if samples<=8:
        sc.cycles.glossy_bounces=3;sc.cycles.diffuse_bounces=1
        sc.cycles.max_bounces=9
    bpy.ops.render.render(write_still=True,scene=sc.name)
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=os.environ.get('Y_OUT',str(DEST/'Model_Y_Performance.blend')))
    sc=sorted(bpy.data.scenes,key=lambda x:x.name)[int(os.environ.get('STAGE','1'))-1]
    prefix=os.environ.get('NAME','frame')
    for item in os.environ.get('CAMS','01').split(','):
        cam=next(x for x in sc.objects if x.type=='CAMERA' and x.name.startswith(item+' '))
        render(sc,cam,Path(os.environ.get('RENDERS',str(DEST/'Gallery')))/(prefix+item+'.png'),int(os.environ.get('WIDTH','900')),int(os.environ.get('SPP','5')),float(os.environ.get('RATIO',str(16/9))))
