"""Reflected direction octahedral encoding, 12+12 bits at painted pixels.
Nonpainted trim gets a neutral inspection shader held across all visualisations.
"""
from pathlib import Path
import sys,os,json,math
from functools import lru_cache
import cv2 as cv,numpy as np,OpenEXR
cv.setNumThreads(1)
root=Path.cwd()
cal=json.loads(Path(__file__).with_name('Cameras.json').read_text())
def cam(a):
    az,elev,d,cx,cz,f=a[:6]
    v=np.array([np.cos(az)*np.cos(elev),np.sin(az)*np.cos(elev),-np.sin(elev)])
    r=np.array([np.sin(az),-np.cos(az),0.])
    at=np.array([cx,0.,cz]);p=at-v*d
    return at,p,np.array([r,-np.cross(r,v),v]),f
def pose(i):
    if i<3:
        par=np.asarray(cal['wide'][i]);at,eye,r,s=cam(par)
        uv=np.r_[590.,280.]+par[6:]
        return eye,r,s,uv/np.r_[1180,520]
    else:
        p=cal['local'][str(i)]
        eye=np.array(p['camera']['p'])
        up=np.r_[0.,0.,1.]
        f=np.array(p['camera']['at'])-eye;f=f/np.linalg.norm(f)
        t=np.cross(f,up);t/=np.linalg.norm(t)
        g=p['roll']
        z=np.cross(f,t)
        t0=t*np.cos(g)-z*np.sin(g);z0=t*np.sin(g)+z*np.cos(g)
        r=np.stack([t0,z0,f])
        return eye,r,p['camera']['lens']*p['width']/36.,np.r_[.5,.5]
def dot(x,y):return np.einsum('...c,...c->...',x,y)
def unit(x):return x/np.maximum(np.sqrt(dot(x,x)),1.e-6)[...,None]
def octa(r):
    xy=r[:,:2]/np.sum(abs(r),axis=1)[:,None]
    x=np.where((r[:,2]<0)[:,None],(1.-abs(xy[:,::-1]))*np.where(xy<0.,-1.,1.),xy)
    v=np.clip(.5+.5*x,0.,1.)
    a,b=np.round(v*[4079.,4095.]).astype('int32').T
    return np.c_[(a>>4)+1,(b>>4),((a&15)<<4)|(b&15)].astype('uint8')
def unpack(rgb):
    h=rgb.astype('float32')
    a=(h[:,0]-1.)*16.+(rgb[:,2]>>4)
    b=h[:,1]*16.+(rgb[:,2]&15)
    q=np.c_[a/4079.,b/4095.]*2.-1.
    z=1.-np.sum(abs(q),axis=1)
    xy=np.where(z[:,None]<0.,(1.-abs(q[:,::-1]))*np.where(q<0.,-1.,1.),q)
    return unit(np.c_[xy,z])
def encode(name,i):
    src=root/(name+'norm%d.exr'%i)
    m=json.load(open(root/(name+'-materials.json')))
    typ={0:0};white=[]
    for a,z in m.items():
        if 'Quicksilver' in a:typ[z]=1
        elif a.startswith('02'):typ[z]=2
        elif any(k in a for k in ['EPDM','Grained','Fender felt','rubber','Pirelli','Tyre','Tire']):typ[z]=3
        elif a.startswith('06'):typ[z]=4
        elif a.startswith('05'):typ[z]=5
        else:typ[z]=6
    look=np.array([typ.get(k,0) for k in range(max(typ)+1)])
    f=OpenEXR.File(str(src));ch=f.channels()
    eye,rot,s,uv=pose(i)
    h,w=ch['ViewLayer.IndexMA.X'].pixels.shape
    out=np.zeros((h,w,3),np.uint8);nerr=[]
    for a in range(0,h,216):
        u=slice(a,min(a+216,h))
        def get(key):return np.stack([ch['ViewLayer.'+key+'.'+v].pixels[u] for v in 'XYZ'],axis=2)
        loc=get('Position')
        idx=look[ch['ViewLayer.IndexMA.X'].pixels[u].astype(np.int32)]
        n=unit(get('Normal'))
        v=unit(((eye-[2398.,0.,0.])*.001).astype('float32')-loc)
        nv=dot(n,v)
        r=2.*nv[:,:,None]*n-v
        # grey levels for trim and running gear only
        mask=idx>0
        paint=idx==1
        t=np.maximum(0.,dot(n,np.array([-.22,-.45,.865],np.float32)))
        hemi=.48+.38*n[:,:,2]
        rim=(1.-abs(nv))**3
        key=.5*t+.45*hemi+.25*rim
        gr=np.array([0,0,20,22,22,36,20])[idx]+key*np.array([0,0,54,44,63,100,70])[idx]
        gr+=np.where(idx==2,17.*np.exp(-((r[:,:,2]-.47)/.09)**2),0.)
        out[u,:,1]=np.clip(gr,0,239).astype('uint8')
        out[u,:,2]=idx
        px=octa(r[paint])
        out[u][paint]=px
        err=np.linalg.norm(unpack(px)-r[paint],axis=-1)*57.296
        nerr.append(err)
    er=np.concatenate(nerr)
    print(i,w,h,'paint px',len(er),'err deg p50,p99,max',np.quantile(er,[.5,.99,1.]).round(4),flush=True)
    cv.imwrite(str(root/(name+'ref%d.png'%i)),out[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,7])
if __name__=='__main__':
    root=Path(sys.argv[1])
    for i in [1,0,2,17,15]:encode(sys.argv[2],i)
