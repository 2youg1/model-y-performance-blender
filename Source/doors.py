"""Inboard door faces, padded rails, tweeters, pull handles and switch packs."""
from body import *
from upholstery import stitch
from cut import inset,offset
import finishes,weave,fascia

def grille():
    m,n,p,out=finishes.pbr('perforation','07   /   Acoustic grille',(.012,.014,.017),.474,.351)
    p.location=(406,220);out.location=(810,220)
    uv=n.node('TexCoord',-1700,269,'Local metres')
    ax=n.node('SeparateXYZ',-1436,267,'Baffle axes')
    n.put(ax,0,uv.outputs['Object']);x,_,z=ax.outputs[:3]
    u=n.math('ADD',x,z,-1195,357);v=n.math('SUBTRACT',x,z,-1195,109)
    w=n.node('CombineXYZ',-946,202,'Fine punched mesh');n.put(w,0,u);n.put(w,1,v)
    sz=n.node('VectorMath',-731,260,'1.72 mm pitch',operation='SCALE')
    n.put(sz,0,w.outputs[0]);n.put(sz,'Scale',.707106781/.00172)
    fr=n.node('VectorMath',-520,268,'Repeat',operation='FRACTION');n.put(fr,0,sz.outputs[0])
    r=n.node('VectorMath',-322,290,'Radius',operation='DISTANCE');n.put(r,0,fr.outputs[0]);n.put(r,1,(.5,.5,0.))
    k=n.ramp(r.outputs[1],[(.229,.0021),(.33,.0256),(.45,.0292)],-121,293,'Apertures')
    n.put(p,'Normal',n.bump(k,.63,.00268,128,-113,'Etched edge'))
    n.put(p,'Base Color',k)
def inboard(x):return 719.+11.62*ease(1620.,2065.,x)-7.*ease(2311.,2533.,x)+9.*ease(2681.,2930.,x)-51.*ease(3170.,3678.,x)
# Trim chart. Coordinates always follow a positive half section, and are
# mirrored only at object creation. The light guide joins the dashboard at Y719.
def upper(x):return B0(x)-77.-19.*ease(2081.,2553.,x)-25.*ease(2852.,3591.,x)
def stripe(x):
    h=fascia.datum(719.)[2]
    return h+(B0(x)-B0(1616.))*.74-9.7*ease(1980.,2357.,x)
def panel(i):
    xa,xb=[(1304.,2575.),(2641.,3662.)][i]
    key=['Front door   /   ','Rear door   /   '][i]
    x,v=grid(L(xa,xb,168),L(0.,1.,81))
    z=mix(314.,upper(x),v)
    # Structural substrate lies behind the rolled top, insert and arm pad.
    y=inboard(x)+15.+22.*gauss(z-544.,131.)+13.*(v-.4)**2
    y-=55.*ease(3470.,3662.,x)*ease(921.,604.,z)
    paired(key+'inner substrate',P(x,y,z+8.),'dash',guide=-Y,thick=38.,bevel=2.55,weighted=False)
    # Rolled upper edge meets the glass run without penetrating the glass.
    x,t=grid(L(xa,xb,188),L(0.,1.,29))
    w=inboard(x)
    z0=upper(x)
    z1=B0(x)-4.45
    dz=z1-z0
    c=P(x,w,z0)
    h=P(x,Y0(x)-10.,z1)
    q=bez([c,c+P(0.,-2.,.89*dz),h-P(0.,.83*(Y0(x)-w),0.),h],t)
    paired(key+'rolled upper',q,'coal',guide=-Y+Z,thick=27.,bevel=1.97,weighted=False)
    tubepair(key+'glass seal',q[:,-1,:]-V(0.,0.,5.),4.37,'seal',11)
    q0=V(0.,-1.5,-.5)+q[:,0,:]
    tubepair(key+'upper junction',q0,1.76,'seatseam',10)
    # The stitched light panel has a second, very soft shoulder under its welt.
    x,u=grid(L(xa+14.,xb-6.,157),L(0.,1.,63))
    z0=upper(x)-.87
    z1=[732.,716.][i]+7.*ease(xb-479.,xb,x)+8.*ease(xa+371.,xa,x)
    z=mix(z0,z1,u)
    y=inboard(x)+1.-14.7*sin(u*pi)**1.32-4.1*gauss(u-.293,.109)-3.8*gauss(u-.062,.088)
    y+=14.*ease(xb-34.,xb,x)+11.*ease(xa+40.,xa,x)
    q=P(x,y,z)
    paired(key+'padded insert',q,'hide',guide=-Y,thick=34.,bevel=4.,bs=5,weighted=False)
    tubepair(key+'lower insert cord',q[:,-1,:]-V(0,1.4,.1),1.3,'pipe',8)
    if not i:
        # A shallow spear above the release, ending before the back seam.
        x,v=grid(st((1617.,2150.,85),(2150.,2317.,36),(2317.,2376.,30)),L(0.,1.,26))
        t=ease(2149.,2360.,x)
        h=(84.9-39.2*ease(1846.,1616.,x)-32.3*t)*(1.-ease(2307.,2390.,x))
        u=stripe(x)
        y=inboard(x)-v*(17.9+3.1*ease(1724.,1980.,x))-3.6*sin(pi*v)-3.35
        y+=1.17*ease(1731.,1617.,x)
        z=u+8.-(h+10.)*v
        q=P(x,y,z)
        paired(key+'carbon eyebrow',q,'cf',guide=-Y,thick=14.,bevel=1.45,weighted=False,uv=weave.chart(q))
        p=q[:,0,:]
        tubepair(key+'brow reveal',p,2.36,'trim',10)
        tubepair(key+'brow hem',q[:,-1,:],1.1,'satin',10)
        xx=st((1617.,1656.,19),(1656.,2199.,93),(2199.,2352.,39))
        zz=stripe(xx)
        def centre(x,v):
            return inboard(x)-v*(17.9+3.1*ease(1724.,1980.,x))-3.6*sin(pi*v)-3.35+1.17*ease(1731.,1617.,x)
        h1=(84.9-39.2*ease(1846.,1616.,xx)-32.3*ease(2149.,2360.,xx))*(1.-ease(2307.,2390.,xx))
        for dz,dy,r,m in [(4.7,.27,1.93,'darksteel'),(-4.84,.4,2.16,'trim'),(0.,1.375,1.61,'amb')]:
            yy=centre(xx,(8.-dz)/(h1+10.))-dy
            line=P(xx,yy,zz+dz+2.1*ease(1676.,1617.,xx))
            tubepair(key+'light guide',line,r,m,12)
    else:
        x,v=grid(L(2666.,3048.,75),L(0.,1.,19))
        h=ease(3053.,2946.,x)
        z=stripe(x)+8.2+v*(-69.*h-10.)
        y=inboard(x)-6.2-15.*v
        q=P(x,y,z)
        paired(key+'carbon eyebrow',q,'cf',guide=-Y,thick=13.,bevel=1.5,weighted=False,uv=weave.chart(q))
        xx=x[:-2,0];zz=stripe(xx)+2.43
        yy=inboard(xx)-10.75
        tubepair(key+'rear reveal',P(xx,yy+1.,zz+3.6),1.99,'trim',11)
        tubepair(key+'rear light guide',P(xx,yy,zz),1.47,'amb',10)
    # Storage bin. A low felt shelf, a profiled return and the open upper edge.
    x0=xa+[366.,136.][i];x1=xb-[101.,236.][i]
    def pocket(x,z,d=0.):return P(x,inboard(x)-.8+7.*ease(697.,401.,z)-d,z)
    p=corners([(x0,606.),(x0+52.,658.),(x1-73.,656.),(x1,596.),(x1-31.,438.),(x0+138.,416.)],
              [76.,47.,86.,92.,63.,81.],16,6.)
    inset(key+'pocket liner',p,pocket,'carpet',-4.8,False,True,8.,thick=34.)
    x,v=grid(L(x0+53.,x1-23.,101),L(0.,1.,29))
    r=(x-x0)/(x1-x0)
    z=mix(394.+25.*sin(pi*r),468.+94.*ease(.049,.644,r),v)
    y=inboard(x)-7.-29.*sin(pi*r)**.51-9.*v
    q=P(x,y,z)
    paired(key+'storage pocket',q,'skirt',guide=-Y,thick=38.,bevel=6.,bs=7,weighted=False)
    tubepair(key+'storage rim',q[:,-1,:]+V(0.,2.86,0.),3.31,'dash',11)
    # Acoustic baffles. In the back the speaker is high, under the grip.
    for sg in [-1.,1.]:
        x0=xa+[226.,99.][i];y0=inboard(x0)-[1.,8.][i]
        z=[548.,633.][i];r=[94.,53.][i]
        c=V(x0,sg*y0,z)
        cyl(key+'woofer   /   bezel',c,Y,r+5.7,29.,'dash',77,rad=8.)
        cyl(key+'woofer   /   grille',c-sg*Y*14.57,Y,r,.88,'perforation',97,rad=.212)
        t=arc(112)
        tube(key+'woofer   /   trim ring',c+P((r+1.5)*cos(t),-sg*14.2,(r+1.5)*sin(t)),1.38,'satin',10,True,Y)
    if not i:
        # Triangular tweeter pod in the inner mirror sail.
        p=corners([(1517.,1016.),(1648.,1015.),(1651.,1134.),(1615.,1117.)],[9.,15.,12.,8.],12,4.)
        def sail(x,z,d=0.):return P(x,sideglass(x,z)-21.2-.22*(z-1016.)-d,z)
        inset(key+'sail',p,sail,'dash',0.,False,True,6.,thick=9.,bevel=1.22,weighted=False)
        inset(key+'tweeter',offset(p,-6.),sail,'perforation',1.,False,True,6.,thick=1.4,bevel=.44,weighted=False)
def arm(i,sg):
    from cabin import plane,shape,linefn
    key=['Front door   /   ','Rear door   /   '][i]
    xa,xe,up=[(1802.,2554.,0.),(2756.,3459.,34.)][i]
    # Four coordinates describe the changing sections of a single continuous
    # handle. The opening behind the grip is clear of the padded insert.
    ds=xe-xa
    cols=[(0.,716.,887.,16.,18.),(11.,697.,880.,22.,22.),(25.,675.,867.,23.,23.),
          (53.,660.,828.,22.,24.),(101.,649.,767.,22.,25.),(144.,650.,732.,22.,26.),
          (180.,657.,714.,29.,30.),(222.,673.,706.,42.,33.),(289.,684.,704.,52.,35.),
          (360.,689.,704.,53.,35.),(ds-118.,701.,715.,43.,35.),(ds-31.,707.,718.,37.,33.),(ds,724.,714.,25.,28.)]
    q=curve(cols,171,style=1);xc=xa+q[:,0];yc=q[:,1];zc=q[:,2]+up
    if not i:
        zc+=46.*ease(xa+20.,xa+174.,xc)
        # Under full forward adjustment the outboard backrest bolster
        # reaches Y659. Reserve a small running clearance along the arm pad.
        edge=629.+39.*ease(1921.,2212.,xc)
        yc+=np.logaddexp(0.,(edge+q[:,3]-yc)*.213)/.213
    def contact(t):
        # A local vertical normal turns with the armrest so the angled grip
        # retains its section where the load is transferred to the switch panel.
        t=A(t)
        crossdir=norm(P(-np.gradient(zc),0.,np.gradient(xc)))
        w=powabs(cos(t),.496);h=powabs(sin(t),.516)
        depth=yc[:,None]+q[:,3,None]*w
        c=P(xc[:,None],sg*depth,zc[:,None])
        return c+crossdir[:,None,:]*(q[:,4,None]*h)[...,None]
    qx=xc.copy()
    pts=contact(arc(48))
    patch(key+'padded grip',pts,'coal',cv=True,cap=True,guide=lambda p:p-p.mean(1,keepdims=True))
    for t in [2.52,2.73]:
        path=contact(t)[:,0]+V(0,-.21*sg,.17)
        stitch(key+'grip stitch',path,4.44,.374,'pipe')
    if not i: up+=46.
    q=curve([(xa+213.,708.*sg,691.+up),(xa+342.,714.*sg,701.+up),(xe,709.*sg,700.+up)],47)
    tube(key+'underlay',q,27.,'dash',18)
    # Raised, slightly canted window switch pack. Four rockers at the wheel.
    multi=sg<0 and not i
    f=plane([xa+269.,sg*690.,740.3+up],X,Y)
    w=62. if multi else 48.
    p=corners([(-74.,-.5*w),(-61.,.5*w),(71.,.5*w),(71.,-.5*w)],15.,8,8.)
    shape(key+'switch bed',p,f,-12.,13.,'satin',3.5)
    def rocker(x,y):
        p=corners([(-14.,-10.8),(14.,-10.8),(14.,10.8),(-14.,10.8)],5.3,7)+V(x,y)
        shape(key+'key recess',p,f,-1.5,3.35,'gap',1.17)
        p=offset(p,-2.1)
        shape(key+'rocker',p,f,.5,5.1,'trim',1.79)
        tube(key+'key edge',f(x+11.7,y+L(-6.38,6.38,11),4.2),.63,'darksteel',8)
        ix=V(-2.,2.,2.,-1.55,-2.);iy=V(-2.46,-2.41,2.28,2.34,-.46)
        tube(key+'key legend',f(x+ix,y+iy,5.69),.165,'ivory',6)
    if multi:
        for x in [-13.4,24.]:
            for y in [-12.4,12.4]:rocker(x,y)
    else:rocker(0.,0.)
    tq=V(-49.,-42.,-42.)+1.
    tube(key+'manual release',f(tq,V(0.,3.72,-3.72),1.115),.17,'pipe',6,True,Z)
    # Door release and its fine white vehicle glyph.
    j=np.argmin(abs(qx-(xa+43.)))
    # The normal to the upper part of the handle points up and aft.
    ctr=pts[j,12]
    dr=pts[j+1,12]-pts[j-1,12]
    f=plane(ctr,Y,-dr)
    p=corners([(-10.8,-14.),(10.8,-14.),(10.8,14.),(-10.8,14.)],6.,8)
    shape(key+'electronic release',p,f,-17.,19.,'trim',2.7)
    p=V(-3.,-2.6,1.,3.,3.,-1.,-3.)
    tube(key+'release symbol',f(p,V(-2.6,2.1,2.1,-.63,-2.59,-2.59,-2.6),2.19),.219,'ivory',6)
def build():
    grille()
    for i in [0,1]:
        panel(i)
        for sg in [-1.,1.]:arm(i,sg)
