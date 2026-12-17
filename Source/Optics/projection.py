"""Compress a buried-scatter function into positive Cycles Beckmann lobes.
Projection is performed once in angular space. No scene, HDRI or image enters this calculation.
"""
from physical import *
from azimuth import damp
from scipy.interpolate import CubicSpline
import time,os
# Representative medium silver, using two end members after calibration.
COARSE=[.14217,.17068,.09705,.18909,.19012,.30442,.11]
FINE=  [.05820,.13344,.11773,.28787,.21822,.38033,.56]
COAT=[1.51,.0022]
DYE=[.292,.276,.269]
LOADING=.62
def target(v,tau=DYE[1]):
    return LOADING*paint(v,[*COAT,tau,*COARSE],coat=False)+(1-LOADING)*paint(v,[*COAT,tau,*FINE],coat=False)
def chart(theta,n=24):
    # Equal-solid-angle sampling plus a higher density near specular reflection and the horizon.
    u=(np.arange(n)+.5)/n
    phis=np.r_[u*pi,u**1.6*1.15]
    a,b=np.meshgrid(u,phis)
    oc,os=cos(theta),sin(theta)
    x=-cos(b)*sqrt(1.-a*a);y=sin(b)*sqrt(1.-a*a)
    return prepare(oc,os,x.flatten(),y.flatten(),a.flatten())
def prepare(oc,os,x,y,z):
    # z = cosine to the light, oc = cosine to the viewer
    i=os+x;j=y;k=oc+z;l=1/sqrt(i*i+j*j+k*k)
    return oc,os,x,y,z,i*l,j*l,k*l,(z,oc,i*i+j*j)
def approx(g,q,return_basis=False):
    zz,xx,x,y,z,hx,hy,hz,v=g
    basis=[damp(z)]
    # Positive lobes with individual centroid, slope stddev, weight and eccentricity.
    for energy,log_a,tilt,stretch in q[1:].reshape((-1,4)):
        ax2=exp(2*(log_a+stretch))
        ay2=exp(2*(log_a-stretch))
        c,s=cos(tilt),sin(tilt)
        mu_o,tu_o=zz*c+xx*s,xx*c-zz*s
        mu_i,tu_i=z*c+x*s,x*c-z*s
        mu_h,tu_h=hz*c+hx*s,hx*c-hz*s
        lam_o=lam(ax2*(tu_o/mu_o)**2,False)
        lam_i=lam((ax2*tu_i*tu_i+ay2*y*y)/(mu_i**2+1e-14),False)
        t=mu_h*mu_h+1e-14
        D=exp(-(tu_h*tu_h/ax2+hy*hy/ay2)/t)/(pi*sqrt(ax2*ay2)*t*t)
        f=D/(4*mu_o*(1+lam_o+lam_i))
        basis.append(np.where((mu_i>0)&(mu_h>0),f,0.))
    if return_basis:return np.array(basis).T
    return np.dot(np.r_[q[0],q[1::4]],basis)
def measure(theta,q,n=58):
    g=chart(theta,n);z=g[-1][0]
    t=target(g[-1])*z
    f=approx(g,q)
    e=abs(f-t)
    w=n*n
    return np.r_[np.mean(t[:w])*pi*2,np.mean(f[:w])*pi*2,
        e[:w].sum()/t[:w].sum(),np.sum(e*e)**.5/np.sum(t*t)**.5,
        np.median(e/(t+.0001))]
