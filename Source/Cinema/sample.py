"""Render the 142 camera anchors, with accurate metric Z in EXR files.
Requires bpy 4.5. The project is never resaved. Cached pairs are skipped.
For the full resolution master render the original .blend animation directly.
"""
from pathlib import Path
import sys,argparse
from dolly import shots
import numpy as np
def plan():
    nodes={}
    for s,count in zip(shots,[12,14,15,14,7,20,17,13,11]):
        t=np.linspace(0.,1.,count+1)
        if s.id in ['05B','06']:t+=.061*np.sin(2.*np.pi*t)
        if s.id=='06':t-=.075*np.sin(np.pi*t)
        k=np.rint(s.first+(s.last-s.first-s.timing[-1])*t).astype(int)
        if s.id=='01':k=np.unique(np.r_[k,14,20,24])
        if s.id=='03':k=np.unique(np.r_[k,300:306])
        if s.id=='08':k=np.unique(np.r_[k,s.last])
        nodes[s.id]=k.tolist()
    return nodes
def capture(src,folder,keys,W,N):
    import bpy
    folder=folder.resolve()
    folder.mkdir(exist_ok=True,parents=True)
    from PIL import Image
    def cached(k):
        rgb=folder/f'{k}.png'
        z=folder/f'{k}.exr'
        if not (rgb.exists() and z.exists()):return False
        with Image.open(rgb) as im:
            if im.size != (W,round(W*804/1920)):
                raise ValueError(f"Different render size at {rgb}. Choose a new cache.")
            im.verify()
        return True
    keys=[k for k in keys if not cached(k)]
    if not keys:return
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve()))
    sc=next(s for s in bpy.data.scenes if s.name.startswith('02 '))
    bpy.context.window.scene=sc
    sc.render.use_persistent_data=True
    sc.render.use_motion_blur=False
    sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
    sc.cycles.filter_width=1.25
    sc.cycles.use_animated_seed=False
    sc.render.resolution_x=W;sc.render.resolution_y=round(W*804/1920);sc.render.resolution_percentage=100
    sc.cycles.samples=N;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_auto_tile=False
    sc.cycles.max_bounces=9;sc.cycles.glossy_bounces=3;sc.cycles.transmission_bounces=8
    sc.cycles.diffuse_bounces=1;sc.cycles.sample_clamp_indirect=5.82
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=13
    sc.view_layers[0].use_pass_z=True
    sc.use_nodes=True
    nt=sc.node_tree;nt.nodes.clear()
    img=nt.nodes.new('CompositorNodeRLayers')
    cmp=nt.nodes.new('CompositorNodeComposite')
    nt.links.new(img.outputs['Image'],cmp.inputs[0])
    dep=nt.nodes.new('CompositorNodeOutputFile');dep.base_path=str(folder)
    dep.format.file_format='OPEN_EXR';dep.format.color_depth='32';dep.format.color_mode='RGB'
    dep.file_slots[0].path='depth_'
    nt.links.new(img.outputs['Depth'],dep.inputs[0])
    import time
    for k in keys:
        start=time.monotonic()
        sc.frame_set(k)
        sc.render.filepath=str(folder/f'building_{k}.png')
        bpy.ops.render.render(write_still=True,scene=sc.name)
        (folder/f'building_{k}.png').replace(folder/f'{k}.png')
        (folder/f'depth_{k:04d}.exr').replace(folder/f'{k}.exr')
        print('Recorded',k,round(time.monotonic()-start,2),'s',time.strftime('%H:%M:%S'),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2]/'Model_Y_Performance.blend')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=8)
    p.add_argument('--shot',choices=list(plan()),nargs='+')
    args=p.parse_args()
    keys=[i for name,frames in plan().items() if not args.shot or name in args.shot for i in frames]
    capture(args.project,args.cache,keys,args.width,args.samples)
