"""Quantify scale of published surface-height plots. Only aggregate statistics used."""
from PIL import Image
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from scipy.signal import windows
panels=[(62,594,420,491,601,45,390),(664,605,399,1073,609,43,380),(1253,596,399,1662,601,43,379),(1878,599,399,2284,603,45,379)]
def heights():
    a=np.array(Image.open('raw-000.png'),float)
    for x,y,n,px,py,h,w in panels:
        # Index colours against the scale in the same panel.
        lut=np.median(a[py+2:py+w-2,px+7:px+h-7],axis=1)
        kc=cKDTree(gaussian_filter(lut,(1.1,0)))
        block=a[y+4:y+n-4,x+4:x+n-4]
        d,k=kc.query(block)
        z=(2.-4.*(k+2.5)/w)
        mask=d>29
        z=z[tuple(distance_transform_edt(mask,return_distances=False,return_indices=True))]
        yield z,16./n,mask.mean()
def profile(z,dx):
    # Typical scale via a plane-removed, tapered radial periodogram.
    n=len(z)
    y,x=np.indices((n,n),dtype=float)/(n-1)
    B=np.stack([x,y,np.ones_like(x)],-1)
    z-=B@np.linalg.lstsq(B.reshape(-1,3),z.ravel(),rcond=None)[0]
    a=windows.tukey(n,.46)
    w=a[None,:]*a[:,None];w/=np.mean(w*w)**.5
    psd=abs(np.fft.fft2(z*w)/n**2)**2
    u=np.fft.fftfreq(n,d=dx)
    f=np.hypot(u[:,None],u[None,:])
    edges=np.array([1/30,1/10,1/3,1/1,1/.3,1/.1])
    def rms(p):return (p.sum())**.5
    seg=np.array([rms(psd[(f>=a)&(f<b)]) for a,b in zip(edges[:-1],edges[1:])])
    sr=np.array([rms((psd*(2*np.pi*f)**2)[(f>=a)&(f<b)]) for a,b in zip(edges[:-1],edges[1:])])
    spec=np.histogram(f.ravel(),np.arange(0,4.01,.0625),weights=psd.ravel())[0]
    return np.array([z.std(),z.min(),z.max()]),seg,sr,spec
if __name__=='__main__':
    stats=[]
    for j,(z,p,f) in enumerate(heights()):
        raw,seg,sr,spec=profile(z.copy(),p);stats.append(spec)
        print(j,'interpolated',round(f,3),'raw',raw.round(3),'RMS height (µm)',seg.round(4),'RMS gradient (mrad)',sr.round(3))
    print('radial 1/16 mm',np.sqrt(np.mean(stats,axis=0))[:36].round(4))
    np.save('spectrum.npy',np.asarray(stats))
