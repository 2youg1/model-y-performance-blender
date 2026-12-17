"""Cut native-size Cycles colour and depth passes at 24 fps. Never enlarge the renders.
Usage: python preview.py FrameCache Film/Quicksilver_Demo.mp4 --audio Film/Score.wav
"""
from pathlib import Path
import sys,subprocess,ctypes as C,functools,tempfile,argparse
import cv2 as cv, OpenEXR, numpy as np
from dolly import shots,shot_at
cv.setNumThreads(1)
here=Path(__file__).resolve().parent
@functools.lru_cache(1)
def load_lib():
    with tempfile.TemporaryDirectory() as d:
        so=str(Path(d)/'reproject.so')
        subprocess.check_call(['g++','-std=c++17','-O3','-ffast-math','-fPIC','-shared',str(here/'reproject.cpp'),'-o',so])
        lib=C.CDLL(so)
        reveal=lib.reveal
        reveal.argtypes=[C.c_int,C.c_int]+[C.c_void_p]*6+[C.c_float]+[C.c_void_p]*5
        reveal.restype=C.c_int
        shutter=lib.shutter
        shutter.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_float,C.c_void_p]
        shutter.restype=None
        return reveal,shutter
@functools.lru_cache(8)
def read(folder,k):
    color=cv.imread(str(folder/f'{k}.png'))
    with OpenEXR.File(str(folder/f'{k}.exr')) as exr:
        depth=exr.channels()['RGB'].pixels[:,:,0].copy()
    assert color.shape[:2]==depth.shape and depth.dtype==np.float32
    s=shot_at(k)
    if s.id in ('02','03','07','08'):
        # Correct isolated bright fireflies only on the distant studio floor.
        floor=(np.arange(depth.shape[0])[:,None]>depth.shape[0]*.47)&(depth>(2.37 if s.id=='03' else 9.75))
        med=cv.medianBlur(color,3)
        firefly=floor&(cv.subtract(color,med).min(axis=2)>45)
        color[firefly]=med[firefly]
    # Keep the antialiased transition pixels on the object when its
    # silhouette passes in front of distant scenery. The image is unaltered.
    near=cv.erode(depth,np.ones((3,3),np.uint8))
    depth=np.where(depth>near*1.125,near,depth)
    if s.id in ('02','07','08'):
        # The distant cyclorama carries a very soft, featureless gradient.
        # Limit background disparity to prevent light seams at its edge.
        depth=np.minimum(depth,np.float32(11.65))
    return np.ascontiguousarray(color),depth
@functools.lru_cache(4096)
def camera(k,W,H):
    p,q,lens,*_=shot_at(k).position(k)
    v=q-p;v/=np.linalg.norm(v)
    r=np.array([v[1],-v[0],0.]);r/=np.linalg.norm(r)
    f=lens*W/36.
    return p*.001,np.array([[f,0.,(W-1)*.5],[0.,f,(H-1)*.5],[0.,0.,1.]])@np.stack([r,np.cross(v,r),v])
def transform(src,k,W,H):
    x,M=camera(src,W,H);y,N=camera(k,W,H)
    return np.ascontiguousarray(np.column_stack((N@np.linalg.inv(M),N@(x-y))),np.float32)
def exposure(c,d,k):
    s=shot_at(k)
    if s.id in ('08','02','07'):return c
    nxt=k+1 if k<s.last else k-1
    h,w=d.shape;M=transform(k,nxt,w,h)
    frame=np.empty_like(c)
    load_lib()[1](w,h,c.ctypes.data,d.ctypes.data,M.ctypes.data,.14,frame.ctypes.data)
    return frame
def interpolate(folder,a,b,k):
    c,d=read(folder,a)
    if a==k or a==b:return exposure(c,d,k),0
    other,depth=read(folder,b)
    if b==k:return exposure(other,depth,k),0
    va=vb=None
    if shot_at(k).id=='04':
        va,vb=d,depth
        from through import transmitted
        d=transmitted(folder,a,b,camera,transform,read)
        depth=transmitted(folder,b,a,camera,transform,read)
    h,w=d.shape
    A,B=[transform(t,k,w,h) for t in (a,b)]
    out=np.zeros_like(c);holes=np.zeros((h,w),np.uint8)
    i=(k-a)/(b-a)
    zbuf=np.zeros_like(d)
    n=load_lib()[0](w,h,*[x.ctypes.data for x in (c,d,A,other,depth,B)],i,out.ctypes.data,holes.ctypes.data,zbuf.ctypes.data,
                   None if va is None else va.ctypes.data,None if vb is None else vb.ctypes.data)
    if n:
        # Fill only uncovered pixels from the closest visible target pixel.
        _,labels=cv.distanceTransformWithLabels(holes,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
        mask=holes>0
        out[mask]=out[~mask][labels[mask]-1]
    return exposure(out,zbuf,k),n
def pair(nodes,k):
    j=np.searchsorted(nodes,k)
    if j==0:return nodes[0],nodes[0]
    if j==len(nodes):return nodes[-1],nodes[-1]
    return nodes[j-1],nodes[j]
def anchors(folder,s):
    return sorted(int(i.stem) for i in folder.glob('*.exr') if i.stem.isdigit() and s.first<=int(i.stem)<=s.last and i.with_suffix('.png').exists())
@functools.lru_cache(2)
def printing(H,W):
    x,y=np.meshgrid(np.linspace(-1.,1.,W,dtype='f'),np.linspace(-1.,1.,H,dtype='f'))
    glass=1.036-.068*x**2-.037*y**2-.027*(x*y)**2
    return np.repeat(glass[:,:,None],3,axis=2)
def grade(rgb,s,k,between=False,output=None):
    h,w=rgb.shape[:2]
    if output is None:output=(w,h)
    if output[0]>w or output[1]>h:
        raise ValueError(f"Requested {output} exceeds native {w}x{h}. Render new source frames first.")
    # Only compensate the tent footprint in reprojection. Never change
    # the pixel grid of a full-size frame, including the highlight pass.
    x=rgb.astype('f')
    if between:
        y=cv.addWeighted(x,1.21,cv.GaussianBlur(x,(5,5),.84),-.21,0.)
    else:
        y=x.copy()
    if s.id in ['01','06','07','08','02']:
        hot=np.maximum(x-205.,0.)
        for _ in range(3):hot=cv.blur(hot,(21,21))
        y+=hot*.18
    y=cv.multiply(y,printing(h,w))
    if k<10:y*=np.float32(.13+.87*np.sin(k/10*np.pi*.5)**2)
    y=np.clip((y-2.8)*1.033+1.4,0,255).astype('uint8')
    if output==(w,h):return y
    return cv.resize(y,output,interpolation=cv.INTER_AREA)
def ffmpeg(out,audio,w,h):
    cmd=['ffmpeg','-nostdin','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','bgr24',
        '-s:v',f'{w}x{h}','-framerate','24','-i','pipe:0']
    if audio:cmd+=['-i',str(audio),'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k']
    cmd+=['-c:v','libx264','-preset','medium','-crf','13','-threads','2','-g','96','-vf',
        'scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
        '-color_trc','bt709','-movflags','+faststart','-metadata','title=Quicksilver / Model Y Performance',
        '-metadata','comment=Cycles motion study / Blender 4.5 LTS, 24 fps',str(out)]
    return subprocess.Popen(cmd,stdin=subprocess.PIPE)
def render(folder,out,audio=None,first=1,last=816,output=None,dump=None):
    out.parent.mkdir(parents=True,exist_ok=True)
    if dump:dump.mkdir(parents=True,exist_ok=True)
    if first<1 or last<first or last>816:
        raise ValueError("Invalid frame range")
    from PIL import Image
    sizes=set()
    for shot in shots:
        if shot.first>last or shot.last<first:continue
        seq=anchors(folder,shot)
        if not seq or seq[0]!=shot.first or seq[-1]!=shot.last:
            raise ValueError(f"Missing cut anchors in shot {shot.id}")
        for frame in seq:
            with Image.open(folder/f'{frame}.png') as im:sizes.add(im.size)
    if len(sizes)!=1:raise ValueError(f"Inconsistent source sizes: {sizes}")
    native=sizes.pop()
    if output is None:output=native
    if any(o>n or o%2 or o<2 for o,n in zip(output,native)):
        raise ValueError(f"Use an even size at or below the native dimensions {native}")
    print('Native rendering',native,'output',output,flush=True)
    enc=ffmpeg(out,audio,*output)
    for s in shots:
        if s.first>last or s.last<first:continue
        keys=anchors(folder,s)
        assert len(keys)>=2 and keys[0]==s.first and keys[-1]==s.last,(s.id,keys)
        holes=[]
        for k in range(max(s.first,first),min(s.last,last)+1):
            a,b=pair(keys,k)
            x,n=interpolate(folder,a,b,k)
            holes.append(n/x.shape[0]/x.shape[1])
            c=grade(x,s,k,k not in (a,b),output)
            if dump is not None and (k%8==0 or k in [s.first,s.last]):
                cv.imwrite(str(dump/f'{k}.png'),c)
            enc.stdin.write(c.data)
        print(s.id, 'anchors',keys,'gaps mean & max pct',round(np.mean(holes)*100,3),round(max(holes)*100,3),flush=True)
    enc.stdin.close()
    if enc.wait():raise RuntimeError('ffmpeg failed')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cache',type=Path);ap.add_argument('out',type=Path)
    ap.add_argument('--audio',type=Path);ap.add_argument('--dump',type=Path)
    ap.add_argument('--first',type=int,default=1);ap.add_argument('--last',type=int,default=816)
    ap.add_argument('--width',type=int,help='Optional downsize only. Default is the original pixel grid.')
    args=ap.parse_args()
    render(args.cache,args.out,args.audio,args.first,args.last,None if not args.width else (args.width,round(args.width*804/1920/2)*2),args.dump)
