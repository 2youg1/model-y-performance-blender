"""Render local surface-normal fields, independent of light and ray noise.

Only a copy in memory is changed. The diagnostic output is an encoded NORMAL,
not a beauty image. Compare angular departures from a common smooth baseline.
"""
import os,sys
from pathlib import Path
from math import pi
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import OpenEXR, bpy, skin
from coating import Graph
root=Path(__file__).resolve().parents[2]
def diagnostics(src,out,width=1280):
    bpy.ops.wm.open_mainfile(filepath=str(src))
    sc=next(a for a in bpy.data.scenes if a.name.startswith('01 '))
    ob=next(o for o in sc.objects if o.type=='MESH' and o.data.shape_keys)
    key=ob.data.shape_keys.key_blocks[1]
    m=ob.data.materials[0]
    m.cycles.emission_sampling='NONE'
    t=m.node_tree
    n=Graph(t)
    # Instantiate the actual normal group of the car.
    g=next(x for x in bpy.data.node_groups if x.name.startswith('QS    /    07'))
    gs=n.sub(g,-800,450,'Clear film')
    gs.inputs['Waviness · µm'].default_value=0.
    a=n.vec('ADD',gs.outputs[0],(1.,1.,1.),-440,418)
    a=n.vec('SCALE',a,.5,-193,415)
    e=n.node('Emission',100,403,'Diagnostic normal')
    n.put(e,'Color',a)
    t.links.new(e.outputs[0],next(o for o in t.nodes if o.type=='OUTPUT_MATERIAL').inputs[0])
    sc.cycles.samples=3
    sc.render.threads_mode='FIXED';sc.render.threads=3
    sc.cycles.max_bounces=0;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False
    sc.render.use_persistent_data=True
    sc.render.resolution_x=width;sc.render.resolution_y=round(width*9/16)
    sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='32'
    out.mkdir(exist_ok=True,parents=True)
    res=[]
    for j,item in enumerate(['Level','Mesh','Shader']):
        key.value=float(j==1)
        gs.inputs['Waviness · µm'].default_value=skin.band_rms() if j==2 else 0.
        path=out/(item+'.exr')
        sc.render.filepath=str(path)
        bpy.ops.render.render(write_still=True,scene=sc.name)
        a=OpenEXR.File(str(path)).channels()['RGB'].pixels[:,:,:3].astype(float)*2.-1.
        a/=np.maximum(1.e-12,np.linalg.norm(a,axis=-1,keepdims=True))
        res.append(a)
    rot=np.asarray(sc.camera.matrix_world.to_3x3())
    np.save(out/'axis.npy',rot)
    compare(res,rot,out)
def compare(res,rot,out):
    import csv
    from scipy.ndimage import gaussian_filter
    lev,mesh,sh=res
    # Tilt with respect to a fixed laboratory frame, in small-angle milliradians.
    m=(mesh-lev)@rot[:,:2]*1000.
    v=(sh-lev)@rot[:,:2]*1000.
    mm_per_px=28./v.shape[1]
    def rms(t):return np.mean((t*t).sum(-1))**.5
    with (out/'Tilt.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['additional sigma um','mesh RMS mrad','shader RMS mrad','difference RMS mrad','Pearson combined xy'])
        for s in (0.,25.,50.,100.,250.,500.):
            a,b=[gaussian_filter(x,(s*.001/mm_per_px,)*2+(0.,)) for x in (m,v)]
            row=[s,rms(a),rms(b),rms(a-b),np.corrcoef(a.ravel(),b.ravel())[0,1]]
            print('ANGULAR',row,flush=True);w.writerow(row)
    np.savez_compressed(out/'gradients.npz',mm_per_px=mm_per_px,level=(lev@rot[:,:2]*1000.).astype('f'),mesh=m.astype('f'),shader=v.astype('f'))
if __name__=='__main__':
    diagnostics(Path(os.getenv('LAB_PATH',root/'Paint_Lab.blend')),Path(os.getenv('OUT',root/'Technical'/'Relief'/'Raw')),int(os.getenv('WIDTH',1280)))
