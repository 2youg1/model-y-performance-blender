"""Dashboard and wraparound light. Interface curves are common to both front doors."""
from body import *
from upholstery import stitch
import weave
def datum(y):
    t=y/719.
    return P(1452.+79.*t**2+65.*t**10,y,1025.-12.*t**2-13.*t**12)
def build():
    import canopy,finishes
    # The windscreen header, demister and roll over the ambient light.
    def f(y,x,z):
        a=(y/719.)**2
        # The air slot is almost straight across the wheel. The ends of the
        # upper cap turn forward around the A-pillars independently.
        shoulder=ease(.458,1.,a)
        height=z+.184*np.maximum(0.,-z-8.)+.022*shoulder*np.maximum(0.,-z)
        return datum(y)+P(x*(1.-.285*a-.093*shoulder),0.,height)
    ys=L(-715.,715.,239);y=ys[:,None]
    def between(key,mat,points,thick,guide=X+Z,r=.44,n=39,style=0):
        s=curve(points,n,style=style)
        q=f(y,s[:,0],s[:,1])
        patch(key,q,mat,guide=guide,thick=thick,bevel=r,bs=3,weighted=False,
              uv=weave.chart(q) if mat=='cf' else True)
        return q
    pos=canopy.on_lite(1468.,ys/730.,-9.1)
    v=L(0.,1.,28)[None,:]
    q=bez([pos[:,None,:],pos[:,None,:]+V(72.,0.,-59.),f(y,-112.,18.),f(y,-56.,16.)],v)
    patch('Cowl   /   glare shield',q,'dash',guide=Z,thick=16.,bevel=.7,weighted=False)
    tube('Cowl   /   windscreen seal',pos,3.19,'seal',14)
    yy=L(-548.,548.,123);one=canopy.on_lite(1468.,yy/730.,-9.1)
    def ql(v):return bez([one,one+V(72.,0.,-59.),f(yy,-112.,18.),f(yy,-56.,16.)],v)
    for v0 in [.364,.413,.464]:
        g=L(0.,1.,6)[None,:]
        q=mix(ql(v0)[:,None,:],ql(v0+.028)[:,None,:],g[...,None])
        patch('Demister   /   grille',q+Z*.8,'gap',guide=Z,thick=2.3,bevel=.33,weighted=False)
    between('Dashboard   /   hood','dash',[(-77.,15.1),(-44.,16.7),(-29.,15.8),(-11.,13.),(-4.,10.2),(-1.5,7.),(-1.,4.),(-1.,-1.),(-7.,-8.)],10.,n=54)
    # A continuous metal lip, light guide, and shadow channel. The luminous
    # filament itself is smaller than the contrasting reveal on either side.
    between('Dashboard   /   channel','trim',[(-4.,9.2),(-.8,7.4),(1.,5.6),(1.6,2.),(.1,-3.),(.6,-5.6),(9.,-12.6)],5.,n=27)
    for x,z,r,m in [(1.3,5.9,1.58,'darksteel'),(2.2,0.,1.52,'amb'),(2.8,-5.4,1.8,'satin')]:
        tube('Dashboard   /   light guide',f(ys,x,z),r,m,13)
    between('Dashboard   /   carbon wrap','cf',[(.4,-5.),(3.8,-5.13),(11.,-6.17),(34.,-11.6),(67.,-21.),(93.,-30.),(112.,-37.),(119.7,-40.),(121.3,-42.),(121.5,-43.4),(121.24,-44.8)],3.15,r=.3,n=63)
    between('Dashboard   /   lower edge','satin',[(109.,-42.),(120.,-43.1),(121.2,-45.1),(121.,-47.5),(118.4,-49.8),(110.,-50.3),(102.,-50.6)],3.4,r=.33,n=21)
    tube('Dashboard   /   satin edge',f(ys,121.,-47.3),1.01,'satin',11)
    # Shadow slot. The caps contract in plan before meeting the door panel.
    between('Airwave   /   internal duct','gap',[(116.,-47.),(79.,-53.),(66.,-56.),(65.,-79.),(69.,-84.),(119.,-88.)],6.,X,n=44,style=1)
    between('Airwave   /   vane','skirt',[(68.,-66.),(93.,-65.),(98.,-66.),(97.,-68.5),(76.,-69.)],1.37,r=.23,n=26)
    between('Airwave   /   lower lip','dash',[(87.,-85.),(118.,-85.6),(147.,-87.6),(179.,-92.),(198.,-98.),(209.,-104.),(213.,-111.),(213.,-117.),(209.,-124.)],7.6,n=52)
    for sg in [-1.,1.]:
        a,b=grid(L(0,1,37),L(0.,1.,53))
        y0=(607.+28.*sin(pi*b)**.513)*sg
        y1=sg*716.
        yy=mix(y0,y1,a)
        q=f(yy,121.6+4.11*sin(pi*b)**1.38+33.75*b**2.13+1.85*a,-42.1-47.86*b)
        patch('Airwave   /   outer cheek',q,'dash',guide=X,thick=9.,bevel=1.8,weighted=False)
        tube('Airwave   /   corner radius',q[0]-X*.19,1.29,'dash',12)
        tube('Airwave   /   lower edge',q[:,-1]+Z*.51,1.73,'dash',13)
        t,v=grid(L(0.,1.,73),L(0.,1.,17))
        x=mix(1395.,1595.+102.*v,t)
        end=P(x,sg*(726.+6.*sin(pi*v)),mix(756.,971.,v))
        patch('Dashboard   /   outer shroud',end,'dash',guide=-Y*sg,thick=31.,bevel=3.6,bs=5,weighted=False)
        qs=f(sg*710.,V(-192.,-85.,-32.,8.,116.,155.,214.,187.,85.,-141.),V(13.,15.,15.,-13.,-46.,-84.,-112.,-164.,-354.,-365.))
        extrusion('Dashboard   /   closeout panel',qs,sg*Y*14.5,'dash',2.1)
    # Curved knee pad. Fit the narrow glovebox reveal directly onto it.
    between('Lower dashboard   /   padded rail','coal',[(206.,-116.),(211.,-118.),(210.,-123.),(206.,-129.),(197.,-133.),(190.,-135.),(177.,-137.),(160.,-141.)],13.,X,n=33)
    tube('Lower dashboard   /   edge cord',f(ys,212.72,-111.5),.916,'seatseam',9)
    for z,x in [(-108.5,212.4),(-118.,211.44)]:stitch('Lower dashboard   /   double stitch',f(ys,x,z),4.63,.42,'belt')
    path=spl([(-387.,-30.),(-365.,31.),(-330.,67.),(-275.,94.),(-203.,127.),(-174.,146.),(-152.,167.),(-140.,181.),(-134.,185.)])
    z=L(-384.,-135.,68)
    q=f(y,path(z),z)
    patch('Lower dashboard   /   fascia',q,'dash',guide=X,thick=16.,bevel=2.,weighted=False)
    p=corners([(155.,-144.),(621.,-144.),(627.,-272.),(601.,-283.),(164.,-283.)],15.,7,4.)
    tube('Glovebox   /   gap',f(p[:,0],path(p[:,1]),p[:,1]),1.32,'gap',9,True,X)
    tube('Lower dashboard   /   reveal',f(ys,path(-150.),-150.),1.91,'seatseam',9)
    # A firewall across both footwells, with opaque upper and side returns.
    q=curve([(-148.,6.),(-34.,-18.),(31.,-44.),(40.,-121.),(30.,-283.),(-23.,-379.),(-153.,-389.),(-204.,-277.),(-213.,-94.)],87,True)
    shell=f(y,q[:,0],q[:,1])
    patch('Dashboard   /   bulkhead',shell,'dash',cv=True,cap=True,guide=lambda p:p-p.mean(1,keepdims=True))
    rect_solid('Footwell   /   toe wall',[1335.,0.,529.],[162.,1418.,443.],'carpet',37.,bs=7)
    for sg in [-1.,1.]:
        w,z=grid(L(0.,1.,42),L(376.,723.,62))
        boot=P(mix(1266.,1639.,w),sg*(593.+115.*ease(.09,.71,w)-7.*gauss(z-576.,117.)),z)
        patch('Footwell   /   side liner',boot,'carpet',guide=-sg*Y,thick=55.,bevel=11.,weighted=False)
    # Outer corner backing behind the tweeter.
    for sg in [-1.,1.]:
        p=V(1432.,sg*674.,820.)
        rect_solid('Footwell   /   end cap',p,[215.,91.,346.],'dash',19.)
