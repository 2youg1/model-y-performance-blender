"""Infer transmitted depth from two views of the front side window.
Only the transparent opening is searched. Sensor flow is projected onto the
epipolar line and clipped to the physical span of the cabin.
"""
import cv2 as cv,numpy as np
from scipy.interpolate import make_interp_spline
from functools import lru_cache
def envelope(rows):
    u,v=np.asarray(rows,'f').T
    return make_interp_spline(u,v,k=5)
# Same front drop-glass stations as body.py. No Blender dependency at encode time.
belt=envelope([(800,739.0),(1120,760.5),(1452,784.7),(1850,805.2),(2280,816.3),
        (2630,812.9),(3040,792.5),(3350,766.2),(3700,724.7),(3970,690.3),
        (4230,669.0),(4600,666.8)])
top=envelope([(1190,672.95),(1350,893.97),(1452,1011.),(1550,1107.64),(1675,1210.59),
        (1850,1323.05),(2010,1401.13),(2190,1465.32),(2390,1509.68),(2580,1530.58),
        (2760,1536.65),(2960,1531.87),(3160,1516.42),(3370,1488.79),(3570,1453.1),
        (3770,1407.38),(3980,1342.2),(4190,1262.75),(4435,1162.),(4640,1069.22)])
@lru_cache(8)
def transmitted(folder,k,k2,camera,transform,read):
    rgb,z=read(folder,k)
    other,_=read(folder,k2)
    H,W=z.shape
    y,x=np.indices(z.shape,dtype='f')
    p,M=camera(k,W,H)
    rays=np.stack([x,y,np.ones_like(x)],axis=2)
    xyz=(p+(rays@np.linalg.inv(M).T)*z[:,:,None])*1000.
    X,Y,Z=xyz.transpose(2,0,1)
    dh=Z-1011.-.04325*(X-1452.)-.00000781*(X-1452.)**2
    mask=(X>1565.)&(X<2582.+.34*dh)&(dh>10.)&(Z<top(X)-16.)
    mask&=abs(Y+belt(X)-.261*dh-.000204*dh**2-3.32)<5.4
    # DIS estimates only correspondences. The trajectory still uses true
    # camera matrices and the depth buffer at mirrors, seams and window trim.
    dis=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(0)
    dis.setVariationalRefinementIterations(7)
    q=dis.calc(cv.cvtColor(rgb,cv.COLOR_BGR2GRAY),cv.cvtColor(other,cv.COLOR_BGR2GRAY),None)
    uv=q+rays[:,:,:2]
    T=transform(k,k2,W,H)
    v=rays@T[:,:3].T
    b=T[:2,3]-uv*T[2,3]
    a=uv*v[:,:,2:]-v[:,:,:2]
    iz=np.sum(a*b,axis=2)/np.maximum(.00001,np.sum(b*b,axis=2))
    zfar=z+1.69
    dist=np.clip(1./np.maximum(iz,.05),z,zfar)
    # Smooth the inferred offset, never the true mirror or window-frame Z.
    # At opaque occluders the epipolar constraint becomes underdetermined.
    delta=cv.GaussianBlur(cv.medianBlur(dist-z,5),(17,17),3.6)
    fade=cv.distanceTransform(mask.astype('uint8'),cv.DIST_L2,5)
    gain=np.minimum(fade/13.,1.)
    return z+delta*gain
