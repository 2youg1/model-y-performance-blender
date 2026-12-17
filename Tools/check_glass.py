"""Compare Cycles ray throughput against an analytical parallel slab.
Run with the Blender Python module. Output is linear RGB, no view transform.
"""
from pathlib import Path
import sys,os,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Source'))
import fenestration as gl
from form import *
import studio,finishes,OpenEXR
def check(angle,samples,outdir,kind='T'):
    G.reset()
    gl.setup();sc=G.scene;G.cams={}
    studio.configure(sc);sc.cycles.use_adaptive_sampling=False
    sc.cycles.max_bounces=24;sc.cycles.transmission_bounces=18;sc.cycles.glossy_bounces=18
    sc.cycles.sample_clamp_indirect=0.;sc.cycles.use_denoising=False
    sc.cycles.samples=samples
    sc.render.image_settings.file_format='OPEN_EXR'
    sc.render.image_settings.color_depth='32'
    sc.render.resolution_x=320;sc.render.resolution_y=48
    sc.world.node_tree.nodes.get('Background').inputs[1].default_value=0.
    sc.camera=studio.camera('Test','Test',[2398,0,7000],[2398,0,0],36.,scale=5.)
    sc.camera.data.lens=50.
    ref=[]
    for j,(key,name,d,rgb) in enumerate(gl.WINDOWS):
        rect_solid(key,[2398+(j-2)*1000,0,0],[994,9000,d],key,rot=(np.deg2rad(angle),0,0),smooth=False)
        ref.append(gl.plate(gl.extinction(rgb,d)*(d*.001),np.cos(np.deg2rad(angle)))[int(kind=='R')])
    finishes.lum('target','Unit source',1.,1.)
    card=rect_solid('Emitter',[2398,0,(-1. if kind=='T' else 1.)*9000],[8200,2640,1],'target',smooth=False)
    card.visible_camera=False
    # Narrow-angle reflection at zero degrees returns toward the camera.
    p=Path(outdir)/'plate.exr'
    sc.render.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    with OpenEXR.File(str(p)) as e:
        band=e.channels()['RGB'].pixels.copy()
    vals=A([band[:,64*j+8:64*j+56].mean((0,1),dtype=np.float64) for j in range(5)])
    return A(ref),vals
if __name__=='__main__':
    times=int(os.environ.get('SAMPLES','200'))
    import csv
    p=Path(os.environ.get('REPORT',str(DEST/'Technical'/'Glazing.csv')))
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, p.open('w',newline='') as file:
        w=csv.writer(file)
        w.writerow(['pane','angle_deg','spp','expected_R','expected_G','expected_B','cycles_R','cycles_G','cycles_B','max_error'])
        for angle in (0.,45.,70.,80.):
            ref,val=check(angle,times,tmp)
            for name,a,b in zip(gl.WINDOWS,ref,val):
                row=[name[0],angle,times,*np.round(a,6),*np.round(b,6),round(float(np.max(abs(a-b))),6)]
                w.writerow(row);print('TEST',*row,flush=True)
