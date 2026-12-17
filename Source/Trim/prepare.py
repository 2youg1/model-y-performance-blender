"""Bake neutral surface fields from Poly Haven CC0 samples.
The maps store material data, not baked lighting. Neither these scans nor
their amplitudes are measurements on a Tesla. The normal field is integrated
in Fourier space and decomposed by physical scale. Unit at the CLI is mm.
"""
from pathlib import Path
import sys,os
import numpy as np
import cv2
from scipy.fft import irfft2,rfft2,fftfreq,rfftfreq
from scipy.ndimage import gaussian_filter
cv2.setNumThreads(1)
out=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else out/'_work'
def zscore(q):
    q=q.astype('float32')
    return (q-q.mean())/max(1e-6,q.std())
def decode(name,dim,count,side,dest):
    def read(tag):
        n=src/(name+'_'+tag+dim+'.jpg')
        raw=cv2.imread(str(n),1 if tag=='nor_gl' else 0)
        if raw is None:raise FileNotFoundError(n)
        if name=='fabric_leather_01' and dim=='4k':
            # The swatch includes a sewn joint running along the warp.
            # All actual seams are geometry. Select an undamaged strip of
            # the same swatch, keeping identical registration on all maps.
            cols=np.arange(716,1120)
            a=np.clip(np.minimum((cols-716)/106.,(1119-cols)/106.),0.,1.)
            alpha=(a*a*(3.-2.*a)).astype(np.float32)[None]
            if raw.ndim==3:alpha=alpha[:,:,None]
            spare=np.roll(raw[:,cols+1567],1313,axis=0)
            raw[:,cols]=np.rint((1.-alpha)*raw[:,cols]+alpha*spare)
        return cv2.resize(raw,(count,count),interpolation=cv2.INTER_AREA).astype('float32')
    a=read('nor_gl')
    # OpenGL normal convention. File row indices increase downwards.
    q=a[:,:,0]-127.5
    gx=(127.5-a[:,:,2])/np.maximum(q,62.)
    gy=(a[:,:,1]-127.5)/np.maximum(q,62.)
    del a
    px=side/count
    x=2*np.pi*rfftfreq(count,px).astype('float32')[None]
    y=2*np.pi*fftfreq(count,px).astype('float32')[:,None]
    k=x*x+y*y
    # Minimise the squared gradient error with periodic boundaries.
    ft=(-1j*x*rfft2(gx)-1j*y*rfft2(gy))/np.maximum(1e-5,k)
    ft[0,0]=0.
    def normalise_sigma(g):return zscore(irfft2(ft*g))
    def gauss(s):return np.exp(-.5*k*s*s)
    pore=normalise_sigma(gauss(.024)-gauss(.278))
    grain=normalise_sigma(gauss(.262)-gauss(2.2))
    # Remove the shape and illumination gradient of the original specimen.
    r=read('Rough');c=read('Diffuse')
    a=zscore(c-gaussian_filter(c,3.6/px,mode='wrap'))
    b=zscore(r-gaussian_filter(r,3.6/px,mode='wrap'))
    if np.mean(pore*a)<0:pore=-pore;grain=-grain
    h=(.872*pore+.427*grain+.311*a)
    shade=.672*a+.184*pore+.225*grain
    gloss=.864*b-.37*a-.287*pore
    tex=np.stack([zscore(t) for t in (h,gloss,shade)],axis=-1)
    tex=np.uint8(np.clip(np.rint(tex*31.+127.5),0.,255.))
    cv2.imwrite(str(out/(dest+'.png')),np.ascontiguousarray(tex[:,:,::-1]),[cv2.IMWRITE_PNG_COMPRESSION,6])
    print(dest,px, np.round(np.std(gx),5),np.round(np.mean(pore*a),4),tex.shape)
if __name__=='__main__':
    decode('fabric_leather_01','4k',2688,204.8,'Emboss')
    decode('scuba_suede','2k',1344,164.,'Fibre')
    decode('leather_white','2k',1664,133.,'Stipple')
