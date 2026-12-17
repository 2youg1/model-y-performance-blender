from physical import *
# Projected Fresnel transmission into a scattering half-space, including extinction.
def trans(c,n=1.51,depth=.276):
    return c*(1-fresnel(c,n))/(1-fresnel(1.,n))*np.exp(-depth*(1/np.sqrt(1-(1.-c*c)/(n*n))-1.))
EDGES=np.array([0.,14.,29.,46.,61.,72.,79.,83.,86.,88.,90.])
FALLOFF=trans(np.cos(np.radians(EDGES)))
def damp(z):
    return np.interp(np.arccos(np.clip(z,0.,1.))*180./pi, EDGES, FALLOFF)/pi
