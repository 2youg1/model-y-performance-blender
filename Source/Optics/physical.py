"""Reference model for a dielectric topcoat on a turbid oriented platelet film.

All directions point away from the surface. Angles of illumination and exit in the same half-plane
have matching signs. Radiance units. The substrate is an effective scattering layer; light paths
with multiple scattering and the primer return are included in the diffuse pedestal.
"""
import numpy as np
from numpy import pi,sqrt,cos,sin,exp
def fresnel(c,n,p=0.5):
    q=sqrt(n*n-1+c*c)
    return p*((n*n*c-q)/(n*n*c+q))**2+(1-p)*((c-q)/(c+q))**2

def lam(t,ggx):
    if ggx: return 0.5*(sqrt(1+t)-1.)
    a=1/sqrt(np.maximum(t,0.39))
    return np.where(t>.39,((.396*a-1.259)*a+1)/((2.181*a+3.535)*a),0.)

def micro(ci,co,h2,alpha,ggx):
    r2=alpha*alpha
    if ggx:
        D=r2/(pi*(h2*(r2-1)+1)**2)
    else:
        D=exp((h2-1)/(h2*r2))/(pi*r2*h2*h2)
    G=1/(1+lam(r2*(1/ci**2-1),ggx)+lam(r2*(1/co**2-1),ggx))
    return D*G/(4*ci*co)

def exterior(i,o,phi):
    # mu_i, mu_o, sum of projected X and Y components **2
    return cos(i),cos(o),sin(i)**2+sin(o)**2+2*sin(i)*sin(o)*cos(phi)
def paint(v,p,pol=.5,coat=True,distribution=(False,False,True)):
    ci,co,r2=v
    n,s0,tau,kd,*packet=p
    # Snell refraction in and out. The cosine-weighted solid angle
    # transforms with 1/n^2 by conservation of etendue.
    ti=sqrt(1-(1-ci*ci)/n**2)
    to=sqrt(1-(1-co*co)/n**2)
    trans=(1-fresnel(ci,n,pol))*(1-fresnel(co,n,pol))/(n*n)
    # Densities are defined before volume loss. Equivalent normal optical depth tau
    # represents single-pass extinction between the top interface and mean flake plane.
    trans*=exp(-tau*(1/ti+1/to))
    h2=(ti+to)**2/((ti+to)**2+r2/n**2)
    total=0.0
    for k,(weight,alpha) in enumerate(zip(packet[::2],packet[1::2])):
        total+=weight*micro(ti,to,h2,alpha,distribution[k])
    # Single scattering attenuation integrated over depth.
    # This uses a direction-independent extinction per track length.
    total=total*(2*ti*to/(ti+to))+kd/pi
    total*=trans
    if coat:
        h2ext=(ci+co)**2/((ci+co)**2+r2)
        ch=.5*sqrt((ci+co)**2+r2)
        total+=fresnel(ch,n,pol)*micro(ci,co,h2ext,s0,True)
    return total

def hemi(c,p,nu=144,nphi=180,coat=False):
    # Integral for basecoat. Use separate integration for the narrow topcoat reflection.
    u,w=np.polynomial.legendre.leggauss(nu);u=(u+1)*.5
    v=exterior(np.arccos(c),np.arccos(u[:,None]),(np.arange(nphi)+.5)*pi/nphi)
    return pi*np.dot(w*u,paint(v,p,coat=coat).mean(1))
