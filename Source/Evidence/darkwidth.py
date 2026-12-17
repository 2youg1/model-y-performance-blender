"""Local 1D edge measurements. Coordinates in original JPEG pixels."""
import numpy as np
from pathlib import Path
import cv2 as cv
cv.setNumThreads(1)
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d
D=Path.cwd()
def analyse(p,x0=800,y0=526,other=False,ys=None):
 if isinstance(p,str):p=cv.imread(str(D/p))
 yy=(p@np.array([.0722,.7152,.2126])).astype('f')
 """centre of dark core at 50% of the near paint either side."""
 out=[]
 for i,line in enumerate(yy):
    y=i+y0
    if not other:
        if y<169 or y>1053:continue
        xmid=round(np.interp(y,[169,530,690,828,1038],[1308,1296,1284,1263,1269]))
    else:
        if y<586 or y>908:continue
        xmid=round(np.interp(y,[568,746,830,934],[855,810,784,775]))
    m=xmid-x0
    # Locate connected dark run. Subpixel linear interpolation at half-brightness.
    h=line[m-18:m+19]
    if len(h)!=37:continue
    mn=float(h.min());xa=m+int(np.argmin(h))-18
    lo=np.median(line[m-34:m-21]);hi=np.median(line[m+21:m+34])
    def cross(u,k):
        side=line[xa:xa+47] if u>0 else line[xa:xa-47:-1]
        if not len(side):return np.nan
        f=mn+(float(k)-mn)
        index=np.flatnonzero(side>=f)
        if not len(index):return np.nan
        j=index[0]
        if j==0:return xa+x0
        return xa+x0+u*(j-1+(f-side[j-1])/(side[j]-side[j-1]))
    a,b=[cross(u,f*.5)for u,f in [(-1,lo),(1,hi)]]
    centre=(a+b)*.5
    if not np.isfinite(centre):continue
    inner,width,shoulder=[],[],[]
    for u,f in [(-1,lo),(1,hi)]:
        c50=cross(u,.5*f)
        offs=np.arange(-3.,15.01,.25)
        p=np.interp(c50+offs*u,np.arange(len(line))+x0,line)
        inner.append(p/f)
    out.append([y,centre,b-a,mn,lo,hi,*(np.array(inner).ravel())])
 return np.array(out)
def brief(a):
 for r in [540,620,680,740,780,810,820,830,840,850,875,910,960,1015]:
    s=a[abs(a[:,0]-r)<6]
    if len(s):
        y,x,w,m,l,h,*p=list(np.median(s,0))
        pl,pr=np.array(p).reshape(2,-1)
        pl=pl[12+np.array([2,4,8,16,28,40])]
        pr=pr[12+np.array([2,4,8,16,28,40])]
        print(f'{int(y):4d} {x:7.2f}  {w:4.2f}  {m:4.1f}  {l:4.0f} {h:4.0f}',np.round(pl*100).astype(int),np.round(pr*100).astype(int))
def full(a,b):
 for y0,y1 in [(535,615),(619,707),(720,799),(825,848),(865,939),(950,1036)]:
    aa=a[(a[:,0]>=y0)&(a[:,0]<=y1)];bb=b[(b[:,0]>=y0)&(b[:,0]<=y1)]
    print(y0,y1,np.round(np.median(aa[:,:4],0),2),np.round(np.median(bb[:,:4],0),2))
if __name__=='__main__':
 import sys
 a=analyse(sys.argv[1],0,0)
 b=analyse(sys.argv[2])
 brief(a);print('Model');brief(b)
 print('dif');full(a,b)
