"""Typesetting and comparative charts for material inspection. Values in pixels."""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw,ImageOps
import numpy as np,cv2 as cv
import os
cv.setNumThreads(1)
root=Path(__file__).resolve().parents[2]
out=root/'Technical'/'Comparisons'
ink='#112333';grey='#475D6A';paper='#F6F7F6';seam='#CAD1D3';teal='#00766C';rust='#A04529';white='#FFFFFF';light='#D4DFE2'
@lru_cache(maxsize=80)
def font(sz,weight):
    if weight.startswith('m'):
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono'+('-Bold' if weight=='mb' else '')+'.ttf',sz)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if weight=='b' else 'Regular')+'.ttc',sz,index=2)
def rgb(a):
    if isinstance(a,(str,Path)):return Image.open(a).convert('RGB')
    if isinstance(a,np.ndarray):return Image.fromarray(a).convert('RGB')
    return a.convert('RGB')
class Panel:
    def __init__(self,w,h,bg=paper):
        self.w=w;self.h=h
        self.pic=Image.new('RGB',(w,h),bg)
        self.d=ImageDraw.Draw(self.pic)
    def t(self,x,y,s,sz,col=ink,style='',anchor='ls'):
        f=font(sz,style)
        self.d.text((x,y),s,col,font=f,anchor=anchor)
        return self.d.textlength(s,font=f)
    def line(self,*pts,fill=seam,w=2):self.d.line(pts,fill,width=w,joint='curve')
    def rect(self,x,y,w,h,col):self.d.rectangle((x,y,x+w-1,y+h-1),col)
    def im(self,x,y,src,wh=None):
        a=rgb(src)
        if wh:a=a.resize(wh,Image.Resampling.LANCZOS)
        self.pic.paste(a,(x,y))
    def heading(self,idx,name,title,sub,margin=62):
        x=margin;w=self.w
        self.rect(x,39,9,24,teal)
        self.t(x+24,60,'MODEL Y    /    PERFORMANCE       +       QUICKSILVER',21,ink,'mb')
        self.t(w-x,60,idx+'    /    '+name,21,teal,'mb','rs')
        self.t(x,133,title,51,ink,'b')
        self.t(x,180,sub,25,grey)
        self.line(x,205,w-x,205)
    def foot(self,s,ref,margin=62):
        x=margin;w=self.w;y=self.h-92
        self.line(x,y,w-x,y)
        self.t(x,y+37,s,21,grey)
        self.t(x,y+68,ref,18,grey)
    def scale(self,x,y,pix,text,dark=True):
        f=white if dark else ink
        bg=ink if dark else white
        n=round(pix)
        self.rect(x-15,y-27,n+130,44,bg)
        self.rect(x,y-8,n,4,f);self.t(x+n+12,y+1,text,19,f,'mb')
    def save(self,file,preview=None):
        path=Path(file);path.parent.mkdir(exist_ok=True,parents=True)
        self.pic.save(path,quality=97,subsampling=0,compress_level=4)
        if preview:self.pic.resize((1050,round(1050*self.h/self.w)),Image.Resampling.LANCZOS).save(preview,quality=93)
def luma(a):
    d=np.asarray(a,dtype=np.float32)/255.
    d=np.where(d<=.04045,d/12.92,((d+.055)/1.055)**2.4)
    return d@np.array([.2126,.7152,.0722],dtype=np.float32)
def boost(a,s0=1.4,s1=8.0,gain=7.5):
    # Finite-width log luminance band, rejecting slow lighting variations.
    # Fixed gain in EV; no per-frame white/black point adjustments.
    signal=np.log2(np.maximum(luma(a),.002))
    lo,hi=[cv.GaussianBlur(signal,(0,0),s) for s in (s0,s1)]
    return np.clip(127.5*(1+gain*(lo-hi)),0,255).round().astype('uint8')
