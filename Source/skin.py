"""Stochastic, metric clear-film topography. Pure NumPy formulation.

Metres in the shader, mm in surface evaluations, micrometres for the height
and milliradians for the derivatives stored in each periodic field. Random
Fourier phases are entirely synthetic. No photographic maps are used.
"""
import numpy as np
from functools import lru_cache
from scipy.spatial.transform import Rotation
from scipy.ndimage import map_coordinates
from math import sqrt, pi
# Domain in mm, grid edge in samples, spatial period intervals in mm, RMS height in micrometres.
# Long- and medium-wave scales are informed by the amplitude range of published
# 16 mm topography plots. Fine-scale power is limited given unknown acquisition MTF.
BANDS=(
    (192.,896,((10.,30.,.17),(3.,10.,.485))),
    (24.,768,((1.,3.,.209),(.30,1.,.030))),
    (6.,512,((.10,.30,.008),))
)
NAMES=('Long   /   3 – 30 mm','Medium   /   0.3 – 3 mm','Fine   /   0.1 – 0.3 mm')
# Six non-parallel projections. A fourth-power partition of unity in variance
# suppresses edge-on stretching. Random spin breaks up repeated motifs.
def axes():
    g=(1+sqrt(5))*.5
    for i,v in enumerate([[0,1,g],[0,-1,g],[1,g,0],[-1,g,0],[g,0,1],[g,0,-1]]):
        z=np.array(v)/np.linalg.norm(v)
        a=np.array([.129,.746,.193])
        u=np.cross(z,a)
        u=u/np.linalg.norm(u)
        r=np.stack([u,np.cross(z,u),z])
        r=Rotation.from_rotvec([0.,0.,i*2.1892+.221]).as_matrix()@r
        shift=np.array([.15431+(i*.37725)%1,.6513+(i*.21678)%1,0])
        yield r,shift
PROJECTIONS=list(axes())
PITCH=1.072
def band_rms():
    return np.sqrt(sum(sd**2 for L,n,b in BANDS for a,z,sd in b))
@lru_cache(maxsize=None)
def texture(index):
    length,n,channels=BANDS[index]
    k=np.fft.fftfreq(n,d=length/n)
    freq=np.hypot(k[:,None],k[None,:])
    # Radial variance per log frequency, log-log interpolation, deliberately
    # smooth at adjacent wavelength bands.
    f=np.array([.032,.068,.11,.153,.218,.281,.34,.407,.47,.59,.72,.84,1.,1.5,2.8,4.,7.,10.])
    power=np.array([.09,.17,.32,.51,.465,.442,.412,.283,.214,.173,.128,.088,.065,.042,.034,.03,.021,.011])**2
    wave=np.maximum(freq,1.e-8)
    scale=np.sqrt(np.exp(np.interp(np.log(wave),np.log(f),np.log(power))))/wave
    rng=np.random.default_rng(13971+527*index)
    noise=np.fft.fft2(rng.normal(size=(n,n)))
    spec=np.zeros_like(noise)
    for lo,hi,sd in channels:
        mask=(freq>=1./hi)&(freq<1./lo)
        s=noise*scale*mask
        spec+=s*(sd*n*n/np.sqrt((abs(s)**2).sum()))
    toreal=lambda a:np.fft.ifft2(a).real
    dx=toreal(2j*pi*k[None,:]*spec)
    dy=toreal(2j*pi*k[:,None]*spec)
    h=toreal(spec)
    return np.stack([dx,dy,h],axis=-1).astype(np.float32)
def surface(points,normal,components=(0,1,2),chunk=100000):
    """Return normal-plane relief and its tangent slope. Input points in mm.
    Identical atlas and linear interpolation to the Cycles shader. The frame
    varies over the macroscopic panel. Its derivative is neglected locally.
    """
    p=np.asarray(points)
    shape=p.shape
    p=p.reshape(-1,3)
    n=np.broadcast_to(normal,shape).reshape(-1,3)
    result=np.zeros((p.shape[0],4))
    for start in range(0,len(p),chunk):
        sl=slice(start,start+chunk)
        nn=n[sl];pp=p[sl]
        norm=np.zeros((len(nn),1))
        delta=result[sl]
        for M,bias in PROJECTIONS:
            w=(nn@M[2:3].T)**4
            norm+=w*w
            if np.max(w)<1.e-7:continue
            plane=pp@M[:2].T*PITCH
            value=np.zeros((len(pp),3))
            for i in components:
                l,N,_=BANDS[i];tex=texture(i)
                ij=((plane/l+bias[:2])*N-.5).T[::-1]
                for k in range(3):
                    value[:,k]+=map_coordinates(tex[...,k],ij,order=1,mode='grid-wrap',prefilter=False)
            delta[:,0]+=w[:,0]*value[:,2]
            delta[:,1:]+=(w*value[:,:2])@M[:2]*PITCH
        delta/=np.sqrt(norm)
        delta[:,1:]-=nn*(delta[:,1:]*nn).sum(-1,keepdims=True)
    return result.reshape((*shape[:-1],4))
if __name__=='__main__':
    print('Prescribed amplitude, micrometres RMS',band_rms())
    for j in range(3):
        s=texture(j)
        print(NAMES[j],np.std(s,axis=(0,1)))
    rng=np.random.default_rng(703)
    for axis in [[1,0,0],[0,1,0],[0,0,1],[.3,.7,.2]]:
        N=np.array(axis)/np.linalg.norm(axis)
        p=rng.uniform(-80,80,size=(43000,3))
        p-=(p@N)[:,None]*N
        a=surface(p,N)
        print(axis,np.std(a[:,0]),np.mean((a[:,1:]**2).sum(-1))**.5)
