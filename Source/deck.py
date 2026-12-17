"""Bonnet, shoulder crown, fender returns. Leading edge doubles as the DRL shutline."""
from canopy import *
hxl=spl([(0,59),(.14,207),(.36,448),(.62,751),(.82,977),(1,1165)])
hxr=spl([(0,134),(.14,292),(.36,551),(.62,864),(.82,1101),(1,1307.639)])
hz=spl([(0,710),(.085,748),(.18,789),(.36,868),(.62,966),(.82,1031),(1,1088)])
hw=spl([(0,538),(.14,571),(.36,616),(.62,663),(.82,695),(1,719)])
hr=spl([(0,722),(.085,766),(.18,810),(.36,889),(.62,984),(.82,1032),(1,1064)])
def hood(t,s):
    wave=sin(pi*t)**2
    x=mix(hxl(t),hxr(t),s*s)
    y=hw(t)*s
    # Large radius domed centre with two soft, stamped shoulders.
    z=hz(t)+(hr(t)-hz(t))*s*s
    z+=sin(pi*t)*(5.4*(s**2-s**8)-10.5*gauss(abs(s)-.738,.201)+3.7*s**10)
    return P(x,y,z)
def hoodedge(t):return hood(t,1.)
def fr_end(s):
    # Section across the rail and up the door opening
    t=clip(s/.426)
    top=rail(A0,t)
    h=character(doorA)[1]
    d=clip((s-.426)/.574)
    zz=mix(B(A0),h,.53*d+.47*d*d)
    xx=doorA(zz)
    return np.where((s<=.426)[...,None],top,side(xx,zz))
lead=spl([(0.,0.),(.12,8.21),(.25,17.21),(.4,22.68),(.529,23.1),
          (.68,13.31),(.795,3.54),(.91,-.219),(1.,0.)],bc=((1,65.),(1,0.)))
def wing_front(s):
    x=134+144*s+(START-278)*s**2.52
    y=538+(ys(START,C(START))-538)*(1.564*s-.564*s*s)
    y=mix(y,W(x)+(ys(START,C(START))-W(START)),.483*fairstep(.66,1.,s))
    z=722+(C(START)-722.)*(.318*s+.682*s*s+.485*s**5*(1.-s))

    # The last part is tangent to the side return. Making the tip slightly
    # narrower also keeps both coordinates regular at the outboard corner.
    e=(1.-s)*fairstep(.46,.997,s)
    z+=e*43.8
    # Ease a slightly upturned arc from the hood blade into the shoulder.
    # This is an actual boundary constraint on the thin-plate solve.
    z+=lead(s)
    y-=e*34.7
    return P(x,y,z)
def loft(t,s):
    # Blend profiles in a common section coordinate with fixed perimeter constraints.
    xEnd=character(doorA)[0]
    xx=mix(START,xEnd,t)
    p0=hoodedge(t);p1=side(xx,CK(xx))
    f=s[...,None]
    fp=wing_front(s)
    fp0=hoodedge(0.)
    fp1=side(START,C(START))
    last=fr_end(s)
    end0=hoodedge(1.)
    end1=side(xEnd,CK(xEnd))
    w=fairstep(-.025,.657,t)
    wp=clip(t)**3.2
    # tangent on top, tight radius descending towards side character
    fx=s*(1.124-.124*s)
    fy=1.-(1.-s)**1.534
    fz=s**2.5
    fac=P(fx,fy,fz)
    morph=sin(pi*s)*sin(pi*t)
    q=mix(p0,p1,fac)
    q+=(fp-mix(fp0,fp1,fac))*(1.-w)[...,None]
    q+=(last-mix(end0,end1,fac))*wp[...,None]
    q+=P(-10*morph,5.7*morph,(3.86+17.5*(1.-t))*morph+4.8*sin(pi*t)*sin(2*pi*s))
    return q
def shape_guide(t,s):
    # Ease the last portion into a continuation of the door's actual surface.
    q=loft(t,s)
    x,y,z=np.moveaxis(q,-1,0)
    # Delay the end of the blend until the shoulder turns into the cant rail.
    taper=.85-.391*fairstep(.27,.98,t)
    a=fairstep(.05,.48,t)*fairstep(taper-.227,taper+.134,s)
    a=mix(a,1.,fairstep(.677,1.,t)*fairstep(.375,.486,s))
    yy=ys(x,z)
    y=mix(y,yy,a)
    return P(x,y,z)
from functools import lru_cache
@lru_cache(maxsize=1)
def stamping():
    from fair import Fairing,sampler
    t,s=grid(137,95)
    q=loft(t,s)
    N=norm(V(0.,1.,1.))
    g=Fairing(q,[X,cross(N,X),N],smooth=(.046,.058))
    p=g.unknown();x,y,z=np.moveaxis(p,-1,0)
    # Constrain the rear of the patch more closely at the continuation of the
    # upper highlight. Let the longitudinal curvature run out slowly at the DRL.
    a=fairstep(.226,.666,t)*fairstep(.487,.776,s)
    delta=np.clip((ys(x,z)-y)/.96,-17.,17.)*a
    g.guide(delta,1.+1.15*a)
    lx=116.*(.72+.28*fairstep(.05,.32,t))
    ly=48.-31.*fairstep(.465,.664,s)*fairstep(.263,.943,t)
    g.bend(lx,ly)
    h=.01
    val=s[-1]
    u=val/.426
    nr=norm(cross(rail(A0+h,u)-rail(A0-h,u),rail(A0,u+.0001)-rail(A0,u-.0001)))
    x,y,z=fr_end(val).T
    a=(ys(x+h,z)-ys(x-h,z))/(2*h)
    b=(ys(x,z+h)-ys(x,z-h))/(2*h)
    ns=norm(P(-a,1.,-b))
    nt=np.where((val<.426)[:,None],nr,ns)
    g.tangent((0,-1),nt,1550.*ease(0.,.12,val)*ease(1.,.92,val))
    # Hood return has a different fold radius. Align its long transverse reflection.
    t0=t[:,0]
    nh=norm(cross(hood(t0+.0001,1.)-hood(t0-.0001,1.),hood(t0,1.0001)-hood(t0,.9999)))
    g.tangent((1,0),nh,286.*ease(.021,.35,t0)*ease(.991,.87,t0))
    # Hold the normal of the adjacent patch on the arch side too.
    x,y,z=fender_line(t[:,-1]).T
    side_n=norm(P(ys(x-h,z)-ys(x+h,z),2.*h,ys(x,z-h)-ys(x,z+h)))
    g.tangent((1,-1),side_n,408.*fairstep(0.,.074,t[:,-1]))
    # Fit the broad crest without introducing a second shoulder.
    br_y,br_z=np.moveaxis(ridge_trace(p[...,0]),-1,0)
    x=p[...,0]
    b=p[...,2]-p[...,1]
    db=b-(br_z-br_y)
    target=(br_z+br_y-p[...,2]-p[...,1])*.70710678
    k=spl([(130.,-.81),(402.,-.69),(614.,-.52),(787.,-.347),
           (940.,-.223),(1130.,-.022),(1282.,.161),(1440.,.308)])(x)
    w=fairstep(270.,539.,x)*fairstep(1.,.79,t)*fairstep(.005,.146,t)
    target+=(db*k-.00255*db*db)*.70710678
    g.guide(target,1.57*gauss(db,29.)*w)
    v=g.fit()
    return sampler(v),g
def fender_line(t):
    x=mix(START,character(doorA)[0],t)
    return side(x,CK(x))

# Transverse station over a slanted plane. An orthogonal graph is regular
# across both the near-horizontal crown and the near-vertical flank.
ridge_trace=spl([(250.,792.,751.),(320.,814.,781.),(430.,846.5,826.5),
    (530.,854.3,864.9),(630.,859.,894.6),(730.,862.,915.8),
    (830.,865.,928.6),(930.,868.,935.8),(1030.,871.,940.4),
    (1130.,873.,944.3),(1230.,874.8,947.8),(1330.,875.4,950.8),
    (1430.,876.,953.1),(1530.,877.,954.7)])

def section_cap(x,b):
    # Newton inversion at a fixed physical station b = z − y.
    z=CK(x)+.76*(b-CK(x)+ys(x,CK(x)))
    for _ in range(5):
        y=ys(x,z)
        yz=(ys(x,z+.08)-y)*12.5
        z+=(b+y-z)/np.maximum(.54,1.-yz)
    return z*2.-b

def fender(t,s):
    q=stamping()[0](t,s)
    x,y,z=np.moveaxis(q,-1,0)
    b=z-y
    hc=y+z
    ref=CK(x)
    d=b-ref+ys(x,ref)
    # Keep the arch lip exactly on the shared side definition. Expand
    # the collar as the surface approaches the A pillar.
    ru=arch_radius(x,ref,XF)
    r=pos(499.-ru,7.5)
    w=fairstep(1.2+r,30.+r*.91+5.*fairstep(1030.,1280.,x),d)
    w=1.-(1.-w)*fairstep(328.,526.,x)*fairstep(1.,.976,t)
    w*=fairstep(1.85,10.,d) + (1.-fairstep(1.85,10.,d))*(1.-fairstep(402.,529.,x))
    if np.any(w<1.):
        hc=A(hc).copy()
        mask=w<1.
        hc[mask]=mix(section_cap(x[mask],b[mask]),hc[mask],w[mask])
    return P(x,.5*(hc-b),.5*(hc+b))
def bonnet():
    G.group=GS+'/12   Front lid & shoulders'
    s,t=grid(L(-.9971,.9971,265),L(0,.9978,158))
    patch('Front lid   /   outer stamping',hood(t,s),'qs',guide=Z,thick=4.5,bevel=1.15,weighted=False)
    G.group=GA+'/26   Shutlines'
    u=L(0.,1.,115)
    seam('Front wing  /  rail joint',rail(A0,u)-P(2.,2.7*u,2.7*(1.-u)),3.77,'gap',True)
    t=L(0.,1.,216);s=L(-1.,1.,214)
    tubepair('Front lid   /   outboard reveal',hoodedge(t)-Z*4.1,3.8,'gap',10)
    seam('Cowl   /   edge gasket',hood(1.,s)-Z*4.8,9.,'gap')
    t,s=grid(L(0,1,115),L(-.024,.024,5))
    q=hood(t,s+1.)-Z*11
    paired('Bonnet   /   inner flange',q,'gap',guide=Z,thick=1.5)
    return q
