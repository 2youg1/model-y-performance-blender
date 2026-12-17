"""Swept crescent and deep return in the rear bumper. All dimensions in mm."""
from body import *
from functools import lru_cache
CUT=802.
JOINT=113.
WHEEL=309.
LIMIT=480.
def direction(a):
    return spl(a)
@lru_cache(maxsize=1)
def spine():
    from stern import fold
    profile=A([(CUT,fold(CUT)),(841.,640.85),(877.,640.5),(905.,639.21),
          (930.,636.5),(948.,632.8),(962.,627.2),(974.,619.5),
          (985.,606.6),(994.,589.),(1003.,561.),(1010.,529.),
          (1017.2,482.),(1022.2,426.),(1025.4,369.),(1026.8,331.6)])
    dist=np.r_[0.,mag(np.diff(profile,axis=0)).cumsum()]
    return CubicSpline(dist*(LIMIT/dist[-1]),profile,bc_type='natural')
def arch_x(z):
    return opening_x(XR,z)
def outer(s):
    from stern import tailbase,U
    v=clip((s-JOINT)/(WHEEL-JOINT))
    x,z=quarterline(1.-v,-1.70)
    x+=(arch_x(z)-x)*np.maximum(1.-(1.-v)*36.,0.)**3
    xe,ze=quarterline(1.,-1.70)
    a=U+END-x
    xj=U+END-xe
    z+=(tailbase(xj)-ze)*fairstep(.07,.0,v)
    w=s/JOINT
    l=mix(CUT,xj,w)
    a=np.where(s<JOINT,l,a)
    z=np.where(s<JOINT,tailbase(l),z)
    w=clip((s-WHEEL)/(LIMIT-WHEEL))
    _,zl=quarterline(0.,-1.70)
    xb=XR+445.
    for _ in range(6):xb=arch_x(sill(xb))
    z=np.where(s>WHEEL,mix(zl,sill(xb),w*.81+w*w*.19),z)
    a=np.where(s>WHEEL,U+END-arch_x(z),a)
    return np.stack([a,z],axis=-1)
def inner(s):
    from stern import split
    v=s/LIMIT
    a=mix(CUT,934.,1.17*v-.17*v*v)
    return np.stack([a,split(a)],axis=-1)
def wall(s,t):
    # A return starts as one pressed, radiused edge. Only the last part
    # curls under against the separate, recessed insert.
    base=A([(36,-39.,-4.46),(42,-29.16,-5.48),(48,-21.5,-6.39),
        (54,-15.1,-7.47),(60,-10.77,-8.37),(64,-8.25,-8.84),
        (68,-5.57,-8.54),(72,-3.56,-7.26),(76,-2.13,-5.55),
        (80,-1.18,-3.88),(84,-.69,-2.44),(88,-.28,-1.12),
        (92,.45,-.34),(96,2.05,-.062),(102,7.,0.)])
    late=A([(36,-39.,-3.63),(42,-25.48,-5.55),(48,-17.,-7.2),
        (52,-14.48,-8.3),(55,-13.2,-9.96),(58,-12.52,-12.63),
        (61,-12.17,-16.4),(64,-11.45,-19.51),(67,-8.64,-21.4),
        (70,-4.01,-21.57),(73,-.48,-20.07),(76,.89,-17.24),
        (79,1.01,-13.7),(82,.68,-9.53),(85,.24,-5.71),
        (88,.01,-2.82),(91,.21,-1.15),(94,.95,-.38),
        (97,2.47,-.055),(102,7.,.0)])
    def cross_section(a):
        return np.moveaxis(CubicSpline(a[:,0],a[:,1:],bc_type='natural')(np.clip(t,36.,102.)),-1,0)
    r,z=cross_section(base)
    r1,z1=cross_section(late)
    develop=fairstep(145.,245.,s)
    return mix(r,r1,develop),mix(z,z1,develop)
def station():
    return st((0.,62.,38),(62.,JOINT,42),(JOINT,184.,89),(184.,235.,66),
              (235.,WHEEL,53),(WHEEL,389.,54),(389.,LIMIT,61))[:,None]
def form(z0,debug=False):
    from stern import wrapped,back,U,split
    s=station()
    p=spine()(s)
    t=norm(spine()(s,1))
    n=np.stack([-t[:,:,1],t[:,:,0]],-1)
    act=fairstep(4.,142.,s)
    j=np.arange(len(z0),dtype=float)[None,:]
    r,z=wall(s,j)
    r0=z0[None,:]-p[0,:,1]
    v0=np.minimum(1.,(z0[36]-z0)/(z0[36]-z0[0]))[None,:]
    v1=(z0-z0[102])[None,:]/(z0[-1]-z0[102])
    lo,hi=clip(v0),clip(v1)
    a,b=inner(s),outer(s)
    # Varying breadth outside the constant-width cross section. Preserve
    # both silhouettes exactly. Spacing is independent on the two sides.
    m=fairstep(0.,85.,s)
    rin=mix(z0[36]-z0[78],-39.,m)
    rout=mix(z0[102]-z0[78],7.,m)
    v=clip((r0-z0[36]+z0[78])/(z0[102]-z0[36]))
    ideal=-39.+46.*v
    rbase=mix(np.clip(r0,z0[36]-z0[78],z0[102]-z0[78]),ideal,m)
    rc=mix(rbase,r,m)
    lo=lo*(1.-.06*m*(1.-lo))
    hi=hi*(1.-.28*m*(1.-hi))
    uv=p+n*rc[...,None]
    for point,f,ofs,sg in [(a,lo,rin,-1.),(b,hi,rout,1.)]:
        nn=point-p-n*ofs[...,None]
        reach=mag(nn)*sg
        tf=f[...,None]
        if sg>0.:
            uv+=nn*tf**2+n*(reach*f*(1.-f))[...,None]
        else:
            # The lines perpendicular to the lip converge on the inside.
            # Turn each one towards the foot of the blade before its focus.
            uv+=nn*tf+n*(5.*f**2*(1.-f))[...,None]
    # Parameter s=0 must be identical, vertex for vertex, to the inner panel.
    uv+=(1.-m[...,None])*(np.stack([0.*z0+CUT,z0],-1)-uv[0])
    # A rounded flare, shallow along the top of the scallop. Its cutout at the
    # bottom meets the upper edge of the dark valance, including the step.
    av=uv[-1,:,0]
    offset=np.where(av<U,split(np.minimum(av,U)),sill(END+U-av))-uv[-1,:,1]
    uv[:,:,1]+=fairstep(356.,LIMIT,s)*offset[None,:]
    depth=act*z*(1.-lo)**1.95
    depth*=1.+.45*fairstep(45.,128.,s)*fairstep(247.,172.,s)
    u,h=np.moveaxis(uv,-1,0)
    q=wrapped(END+U-u,h,depth)
    mi=(((s-220.)>(j-68.)**2*2.7)&(j>=63.)&(j<=74.))[:-1,:-1].astype(int)
    if debug:return q,mi,uv,s
    return q,mi
