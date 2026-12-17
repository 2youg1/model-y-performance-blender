"""Illustrative microscopic coupon of an aluminium-effect basecoat.

Geometry is generated in micrometres, then converted to Blender millimetres.
Every platelet has a closed rim and its own orientation. The broad-phase
separation test uses conservative enclosing cylinders and a spatial hash.
"""
import numpy as np
from itertools import product
from collections import defaultdict
from functools import lru_cache
from math import pi,cos,sin,sqrt,exp
W=2240.
H=1480.
FILM=19.
CLEAR=50.
TARGET_MASS=.05
DENSITY_AL=2.7
DENSITY_RESIN=1.15
@lru_cache(maxsize=1)
def distribution():
    f=TARGET_MASS*DENSITY_RESIN/((1.-TARGET_MASS)*DENSITY_AL+TARGET_MASS*DENSITY_RESIN)
    target=W*H*FILM*f
    grid=defaultdict(list)
    rng=np.random.default_rng(88323)
    mass=0.
    a=[]
    # Rejection against neighbours before generating the detailed shape.
    # Sizes and loading are generic, not a specification for a production paint code.
    for tries in range(170000):
        dia=np.clip(rng.lognormal(np.log(16.8)-.5*.275**2,.275),8,31.)
        ratios=rng.uniform(1.01,1.47)
        rx=dia*.5*sqrt(ratios)
        ry=dia*.5/sqrt(ratios)
        thick=rng.uniform(.79,1.21)
        angle=rng.uniform(0,2*pi)
        u,v=np.clip(rng.normal(0,.056,2),-.215,.215)
        r=rx*1.105+.30
        h=thick*.55+np.hypot(u,v)*r+.096
        if 2*h>FILM-.45:continue
        x=rng.uniform(-W*.5+r,W*.5-r);y=rng.uniform(-H*.5+r,H*.5-r)
        z=rng.uniform(-FILM+h+.17,-h-.17)
        i,j=int((x+W*.5)//48),int((y+H*.5)//48)
        if any(abs(qz-z)<h+qhh and (qx-x)**2+(qy-y)**2<(r+qr)**2
               for ii,jj in product(range(i-1,i+2),range(j-1,j+2))
               for qx,qy,qz,qr,qhh in grid.get((ii,jj),())):continue
        grid[(i,j)].append((x,y,z,r,h))
        a.append([x,y,z,rx,ry,u,v,angle,thick])
        mass+=pi*rx*ry*thick*.929
        if mass>=target:break
    if mass<target:raise RuntimeError('Platelet packing did not converge')
    return np.array(a)
def geometry(K=16):
    q=distribution()
    m=len(q)
    rng=np.random.default_rng(99143)
    x,y,z,rx,ry,u,v,angle,thick=[x[:,None,None] for x in q.T]
    t=2*pi*np.arange(K)[None,None,:]/K
    t=t+rng.uniform(-.057,.057,(m,1,K))
    phase=rng.uniform(0,2*pi,(m,3,1,1))
    rough=1.+.052*np.sin(3*t+phase[:,0])+.024*np.cos(4*t+phase[:,1])+.014*np.sin(7*t+phase[:,2])
    ring=np.array([.53,.935,1.,1.,.935,.53])[None,:,None]
    dz=np.array([-.5,-.5,-.303,.303,.5,.5])[None,:,None]
    tx=rx*np.cos(t)*ring*rough
    ty=ry*np.sin(t)*ring*rough
    tx,ty=tx*np.cos(angle)-ty*np.sin(angle),tx*np.sin(angle)+ty*np.cos(angle)
    # Broad faces are almost planar. A slight corrugation and rounded rim scatter at the perimeter.
    warp=.038*np.sin(2*t+phase[:,0])*ring**2+.025*np.sin(3*t+phase[:,2])*ring**3
    vz=z+tx*u+ty*v+dz*thick+warp
    p=np.stack([x+tx,y+ty,vz],-1).reshape(m,6*K,3)
    p=np.concatenate([p,np.c_[q[:,:2],q[:,2]-q[:,-1]*.5][:,None],np.c_[q[:,:2],q[:,2]+q[:,-1]*.5][:,None]],1)
    idx=np.arange(K,dtype=np.int32);j=(idx+1)%K
    sides=np.vstack([np.stack((idx,j,j+K,idx+K),1)+s*K for s in range(5)])
    caps=np.vstack([np.stack((idx*0+6*K,j,idx),1),np.stack((idx*0+6*K+1,idx+5*K,j+5*K),1)])
    off=(np.arange(m,dtype=np.int32)*(6*K+2))[:,None,None]
    return p.reshape(-1,3)*.001,(off+sides).reshape(-1,4),(off+caps).reshape(-1,3)
def stats():
    q=distribution()
    p,s,c=geometry()
    tri=np.vstack([c,s[:,[0,1,2]],s[:,[0,2,3]]])
    volume=0.
    for idx in range(0,len(tri),50000):
        t=p[tri[idx:idx+50000]]
        volume+=np.einsum('ij,ij->',t[:,0],np.cross(t[:,1],t[:,2]))/6
    f=volume*1.e9/(W*H*FILM)
    weight=f*DENSITY_AL/(f*DENSITY_AL+(1-f)*DENSITY_RESIN)
    qd=2*np.sqrt(q[:,3]*q[:,4])
    return dict(count=len(q),mean_size_um=qd.mean(),mean_thickness_um=q[:,8].mean(),orientation_sd_deg=np.degrees(np.std(np.arctan(q[:,5:7]))),volume_fraction=f,mass_fraction=weight,height_range_mm=[p[:,2].min(),p[:,2].max()])
if __name__=='__main__':print(stats())
