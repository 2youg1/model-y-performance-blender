"""Arachnid 2.0 wheel, staggered pneumatic carcasses and ventilated brakes."""
from body import *
import insignia,rolling,pneumatic
from lettering import text_mesh
class Wheel:
    def __init__(self,rear):
        self.rear=rear
        self.label='Rear' if rear else 'Front'
        self.diam=21.*25.4
        self.r=self.diam*.5 + (275. if rear else 255.)*.35
        self.b=137.5 if rear else 127.5
        self.h=349.4 if rear else 343.
        self.c=V(XR if rear else XF,-811. if rear else -818.,self.h)
        self.rot=(-7 if rear else .0)*pi/180.
        self.f=self.b-4.4
        self.position=self.c
        self.mat='rim'
    def loc(self,r,t,d):
        return self.c+P(r*cos(t),-A(d),r*sin(t))
    def tyre(self,r,t,d):
        return self.loc(r,t,d)
    def wallD(self,r):
        return pneumatic.wall(self.r,self.b,A(r))
    def circum(self,name,r,d,rad,mat,n=423,k=8):
        q=self.tyre(r,arc(n),d)
        tube(self.label+'  /  '+name,q,rad,mat,k,True,-Y)
    def rubber(self):
        r=self.r
        pneumatic.tyre_mesh(self)
        for i,(rad,w) in enumerate([(282.5,.67),(286.4,.33),(290.,.21),(294.,.29),(r-23.,.38),(r-21.,.19)]):
            self.circum('Sidewall bead '+str(i),rad,self.wallD(rad)+.01,w,'letter')
        self.markings()
    def markings(self):
        # Condensed embossed sidewall type. Angles in degrees from the top of the tyre.
        h=(self.r-316.)*.28+3.8
        rad=320.5 if self.rear else 315.1
        def maparc(a,r,lift):
            def fn(x,y,z):
                theta=(90.-a)*pi/180.-x/r
                return self.tyre(r+y,theta,self.wallD(y+r)+lift+z)
            return fn
        def typeon(txt,a,r,size,width,shear=.0,mat='letter',th=.56,off=.38):
            return text_mesh(self.label+'   /   '+txt,txt,maparc(a,r,off),size,width,mat,th,shear,1.05)
        # Low-sheen, micro-ribbed relief with slanted ends. One side carries
        # the model, the other its moulded marque. All strokes are meshes.
        ribs=[];detail=[];tiles=[]
        for a in [-51.,129.]:
            u,v=grid(L(-1.,1.,111),L(-1.,1.,13))
            p=maparc(a,rad,.235)(u*88.+v*9.6,12.1*v,.0)
            patch(self.label+'   /   brand panel',p,'velvet',guide=-Y,thick=.33)
            for mm in L(-87.6,87.6,188):
                v=L(-1.,1.,7)
                ribs.append(maparc(a,rad,.231)(mm+v*9.6,11.94*v,0.))
            for sy in [-1.,1.]:
                detail.append(maparc(a,rad,.25)(L(-88.,88.,103)+sy*9.6,12.35*sy,0.))
        typeon('P  ZERO',-51.,rad,h+.5,136.,.32,th=.66,off=.622)
        typeon('PIRELLI',129.,rad-1.,h-1.8,122.,.065,th=.69,off=.624)
        u,v=grid(L(-60.,48.,98),L(6.,8.89,3))
        patch(self.label+'   /   long P',maparc(129.,rad,.96)(u,v,0),'letter',guide=-Y,thick=.75)
        typeon('ELECT',-27.2,rad-1.2,8.1,42.,.14,'velvet',.36,.19)
        typeon('PNCS',-16.5,rad-.1,6.,33.8,.03,'velvet',.39,.211)
        typeon('275/35 R21' if self.rear else '255/35 R21',-.8,rad-.2,10.9,94.,.142,'velvet',.46,.241)
        typeon('103W  EXTRA LOAD' if self.rear else '98W  EXTRA LOAD',-.8,rad-10.31,4.2,85.,.054,th=.293,off=.153)
        typeon('T2',13.,rad,9.4,13.7,.16,'velvet',.43,.22)
        typeon('OUTSIDE',160.4,rad-4,6.9,50.,.04)
        typeon('RADIAL     TUBELESS',-119.,rad-6.3,5.4,96.)
        typeon('TREAD    POLYESTER   STEEL',-92.,rad-6.7,4.29,119.)
        typeon('SIDEWALL   POLYESTER',-92.,rad+1.7,4.46,93.7,th=.42,off=.233)
        typeon('TUBELESS   STEEL BELTED RADIAL',62.,rad-6,4.48,126.,th=.375,off=.21)
        typeon('HIGH PERFORMANCE',62.,rad+3.3,4.59,86.,th=.36,off=.195)
        for a in [34.,-146.]:
            # Chequered relief, small textured areas and signed mould tabs.
            for j in range(3):
                u,v=grid(L(-1.,1.,9),L(-1.,1.,5))
                for k in range(6):
                    delta=(k-2.5)*16.2+4.14*(j%2)*2.+(j-1)*3.73
                    tiles.append(maparc(a,rad,.21)(delta+u*4.01+1.81*v,(j-1)*6.3+v*3.03,0.))
            for j in [-1.,1.]:
                detail.append(maparc(a,rad,.102)(L(51.*j,88.*j,17),j*9.4,0.))
        for a in [-70.,-12.,18.9,50.,83.,100.,151.,-114.,-80.,-171.]:
            for ix in range(16):
                v=L(-7.,7.,9)
                ribs.append(maparc(a,rad,.079)(ix*1.04+v*.32-7.5,v,0.))
        # Shoulder markers are repeated independently of the tread pitch.
        for i,t in enumerate(arc(12)):
            a=t*180./pi
            pt=self.tyre(rad+13,t,self.wallD(rad+13))
            cyl(self.label+'   /   registration dot',pt,-Y,.81,.46,'letter',12)
            u,v=grid(L(-1.,1.,7),L(.0,1.,8))
            rr=self.r-17.9
            tiles.append(maparc(a,rr,.18)(u*(3.82-3.61*v),v*4.2-2.16,0.))
        # Fine interrupted radial ribs and circumferential mould parting marks.
        for j in [0.,180.]:
            for sy in [-1.,1.]:
                a=L(-61.,61.,237)+j
                r=rad+14.22*sy
                detail.append(self.tyre(r,(90.-a)*pi/180.,self.wallD(r)+.04))
        segments(self.label+'   /   moulded ribs',ribs,.139,'velvet',6)
        segments(self.label+'   /   mould boundaries',detail,.214,'letter',7)
        batch(self.label+'   /   checkered relief',tiles,'letter',thick=.28)
        # Valve-side alignment witnesses and fine vent marks with cut ends.
        for sy in [-1.,1.]:
            pegs=[]
            for j,a in enumerate(arc(58,.062*sy)):
                r=self.r-18.8-.94*sin(j*1.81)
                t0=norm(V(.351*cos(a),-sy,.351*sin(a)))
                u,v,d=basis(t0);b=arc(7)
                dr=V(.341,.273,.252,.185)
                base=self.tyre(r,a,sy*self.wallD(r))-t0*.12
                pegs.append(base+(cos(b[:,None])*u+sin(b[:,None])*v)[:,None,:]*dr[None,:,None]+t0*A([-.12,.17,.68+.101*cos(j),.77+.101*cos(j)])[None,:,None])
            batch(self.label+'   /   mould vents',pegs,'tyre',cu=True)
    def rim(self):
        c=self.c;f=self.f;r=self.rot
        # Forged barrel, rolled flanges, outer turned lip
        prof=[(268,-f-2),(272,-f+2),(273,-f+6),(270,-f+10),(263,-f+15),(260,-f+36),(247,-f+69),(239,2),(242,38),(247,f-12),(261,f-5),(267,f+1.7),(273,f+2.9),(276,f+2.4),(277,f),(276,f-3.6),(267,f-10),(264,f-37),(262,-f+15)]
        turn(self.label+'   /   barrel',c,-Y,prof,'barrel',192,True,reverse=True)
        turn(self.label+'   /   bead rim',c,-Y,[(265,f-15),(267,f-3.6),(270,f-.8),(272,f+.76),(274,f+1.38),(275.6,f),(273,f-2),(269,f-7)],'rim',216,True,reverse=True)
        for i,(rad,d,w) in enumerate([(274.1,f+1.65,.64),(268.4,f+1.28,.91),(264.6,f-.37,.73)]):
            tube(self.label+'   /   machined radius '+str(i),self.loc(rad,arc(246),d),w,'darksteel' if i!=1 else 'rim',8,True,-Y)
        # The star is a compound, Y-section forging. The aero insert is a separate pressed cap.
        alpha=spl([(18.,12.7),(27.,14.8),(45.,13.6),(66.,12.45),(81.,12.50),(96.,13.78),
                   (112.,15.67),(137.,18.42),(163.,20.75),(184.,22.13),(218.,23.63),(253.,24.92),(281.,25.48)])
        height=spl([(21,-34.9),(35,-29.7),(69,-21.8),(114,-10.28),(155,-3.35),(191,1.04),(244,2.45),(267,1.5),(279,-.35),(282,-2.35)])
        self.height=height
        lip=[(267.,-2.9),(270.,1.5),(272.,2.),(278.,2.45),(279.6,2.),(280.45,1.2),(280.7,.4),(280.7,-.6),(280.2,-1.6),(277.,-2.3),(272.,-2.6)]
        turn(self.label+'   /   forged face lip',c-Y*f,-Y,lip,'rim',256,True,reverse=True)
        tube(self.label+'   /   face gasket',self.loc(281.12,arc(256),f-.43),1.05,'gap',10,True,-Y)
        # The rim pocket shares its boundary with the cap. The radial
        # profile is even at the tip so the turned groove has no cusp.
        fillet=[(0.,132.7),(6.7,134.8),(14.1,140.25),(23.4,152.8),(34.,169.8),(46.2,192.9),
                  (57.,217.2),(67.2,245.),(71.,259.)]
        seat0=spl(fillet+[(84.,312.),(128.,490.)],bc=((1,0.),(1,4.12)))
        def forged(rr,u):
            root=ease(13.,40.,rr)*ease(168.,73.,rr)
            # A narrow radiused arris on the die-cast centre evolves into
            # two convex lobes. The exterior has a rolled bevel, the insert
            # seat has a curved drawn transition rather than a planar step.
            crown=(1.-u*u)*(5.68*root+1.88)+1.87*root*gauss(u,.335)
            arm=.5*((rr-69.)/169.+np.hypot((rr-69.)/169.,.045))
            m=.74*np.sqrt(arm)
            w=.51-.229*arm
            fork=5.2*(gauss(u-m,w)+gauss(u+m,w))*fairstep(58.,130.,rr)*fairstep(263.,172.,rr)
            edge=-1.38*u**4-3.68*u**14-.64*u**40
            tangent=rr*alpha(rr)*pi/180.*np.hypot(u,.012)
            d0=(rr-seat0(tangent))/np.hypot(1.,seat0(tangent,1))
            chair=fairstep(-12.8,-2.19,d0)*fairstep(278.,272.35,rr)
            depth=mix(crown+fork+edge,-1.91,chair)
            return f+height(rr)+depth
        def angle(rr,u):
            return a+alpha(rr)*pi/180.*u+.008*sin((rr-20.)/258*pi)
        for ii,a in enumerate(arc(5,pi/2+r)):
            label=self.label+'  /  Y%02d  '%(ii+1)
            rr,u=grid(st((21.,29.,8),(29.,81.,18),(81.,152.,29),(152.,248.,34),(248.,277.,12)),st((-1.,-.81,10),(-.81,.81,49),(.81,1.,10)))
            r0=rr+(5.5*abs(u)**2.65-.88)*ease(49,21,rr)
            ang=angle(r0,u)
            dis=forged(r0,u)
            q=self.loc(r0,ang,dis)
            # The web extends along the axle and rolls continuously into its walls.
            # A direct loft avoids offset-surface folds at the foot of the fork.
            def edge(j,sg):
                r=rr[:,j,None];a0=ang[:,j,None]
                side=A([.21,.56,.88,1.23,1.55,1.63,1.72,1.65,1.26,.38,-1.2])
                dd=A([.29,.79,1.49,2.43,3.86,6.72,13.,18.,21.,22.5,23.4])
                s=ease(21.,94.,r)*.81+.19
                h=dis[:,j,None]
                return self.loc(r0[:,j,None],a0+sg*side*s/r,h-dd)
            top=edge(-1,1);bot=edge(0,-1)
            n,m=rr.shape
            levels=top.shape[1]
            # The back face stays concentric with the barrel. At each end, use a
            # mapped quad grid instead of a single non-planar polygon.
            rback=mix(r0[:,0,None],r0[:,-1,None],(1.+u)*.5)
            rback=mix(rback,r0,1.-abs(u)**3)
            radedge=1.2*(ease(21.,94.,rr)*.81+.19)
            phase=ang-u*radedge/rr
            disback=dis-23.4
            disback=mix(disback,f+height(rr)-29.,.81*(1.-u*u))
            qback=self.loc(rback,phase,disback)
            q=np.concatenate((q,top,qback[:,-2:0:-1],bot[:,::-1]),1)
            total=q.shape[1]
            fs=[gridface(n,total,cv=True)];vs=[q.reshape(-1,3)]
            uv=[np.stack(grid(L(0.,.877,n),L(0.,1.,total)),axis=-1).reshape(-1,2)]
            for j,outside in enumerate([0,n-1]):
                serial=np.zeros((levels+1,m),np.int32)
                serial[0]=np.arange(m)
                serial[-1]=m-1+levels+np.arange(m)[::-1]
                serial[:,0]=(-np.arange(levels+1))%total
                serial[:,-1]=m-1+np.arange(levels+1)
                P0=q[outside,:m];P1=q[outside,serial[-1]]
                cross_section=grid(A([.0,.29,.79,1.49,2.43,3.86,6.72,13.,18.,21.,22.5,23.4])/23.4,(u[0]+1)*.5)
                l,fraction=cross_section
                end=mix(P0,P1,l[...,None])
                end+=(q[outside,serial[:,0]][:,None,:]-end[:,0,None,:])*(1.-fraction[...,None])**4
                end+=(q[outside,serial[:,-1]][:,None,:]-end[:,-1,None,:])*fraction[...,None]**4
                serial+=outside*total
                addition=end[1:-1,1:-1].reshape(-1,3)
                serial[1:-1,1:-1]=(sum(map(len,vs))+np.arange(len(addition))).reshape(levels-1,m-2)
                vs.append(addition)
                gridfaces=serial.reshape(-1)[gridface(*serial.shape)]
                fs.append(gridfaces if j else gridfaces[:,::-1])
                uv.append(np.stack((.898+.097*l,.49*fraction+j*.5),axis=-1)[1:-1,1:-1].reshape(-1,2))
            mesh(label+'Forged branch',np.vstack(vs),np.vstack(fs),'rim',uv=np.vstack(uv))
            # The black insert is seated in a shallow pocket. The rolled edge has
            # independent geometry, so it still catches a highlight at glancing angles.
            # Outline in developed arc length. The fork throat stops well
            # inside the outer cap, with the thin reveal visible all around.
            ctrl=fillet+[(71.33,265.8),(69.74,269.),(65.5,270.1),(38.,270.3),(0.,270.35)]
            outline=curve(ctrl+[(-x,y) for x,y in ctrl[-2:0:-1]],n=185,cyclic=True)
            mid=V(0.,219.)
            def blank(s,v=0.):
                tr=mix(mid,outline[:,None,:],s[...,None])
                x,rr=tr[...,0],tr[...,1]
                t=a+x/rr+.008*sin((rr-20.)/258.*pi)
                depth=f+height(rr)+1.26+1.65*(1.-s*s)+.31*gauss(rr-163.,17.)+v
                return self.loc(rr,t,depth)
            u=st((.00025,.73,24),(.73,.94,10),(.94,1.,7))[None,:]
            q=blank(u,-.78*ease(.961,1.,u)-.31*ease(.75,1.,u))
            patch(label+'Aero cap',q,'blade',guide=-Y,cu=True,thick=2.95)
            tube(label+'Elastomer reveal',blank(A([[1.024]]),.32)[:,0],1.76,'gap',10,True,-Y)
            tube(label+'Rolled radius',blank(A([[.984]]),.01)[:,0],.62,'darksteel',9,True,-Y)
            # Outer aero vanes bridge the barrel between spokes
            u,v=grid(st((-1.,-.8,6),(-.8,.8,28),(.8,1.,6)),st((.0,.074,6),(.074,.97,21),(.97,1.,4)))
            rr=mix(203.2+6.4*u**2,277.3-1.6*u**2,v)
            theta=a+(pi/5)+u*(pi/5-alpha(rr)*pi/180.-.008)+.008*sin((rr-23.)/248*pi)
            q=self.loc(rr,theta,f+height(rr)-6.95+5.1*v+1.6*(1-u*u)-.92*fairstep(.118,0.,v))
            patch(label+'Aero bridge',q,'blade',guide=-Y,thick=4.6,bevel=.97,weighted=False)
            if ii==2:
                a0=a+pi/5+.006
                vext=norm(V(.15*cos(a0),-1,.15*sin(a0)))
                p=self.loc(228.,a0,f-6.25)
                cyl(self.label+'   /   valve pocket',p,-Y,10.5,12.8,'gap',35,rad=1.18)
                cyl(self.label+'   /   valve stem',p+vext*7.,vext,4.28,15.4,'seal',29,rad=.54)
                cyl(self.label+'   /   valve cap',p+vext*13.2,vext,5.,8.9,'skirt',48,rad=1.13)
                ua,ub,dc=basis(vext)
                lines=[]
                for rot in arc(27):
                    hub=p+5.*(ua*cos(rot)+ub*sin(rot))
                    lines.append(A([hub+vext*10.25,hub+vext*16.52]))
                segments(self.label+'   /   valve knurling',lines,.162,'seal',6)
        cyl(self.label+'   /   hub core',c-Y*(f-67),-Y,78.,48.,'barrel',96,rad=4.)
        qs=[]
        for a in arc(5,pi/2+r+pi/5):
            p=self.loc(56.,a,f-49)
            cyl(self.label+'   /   lug cup',p,-Y,12.,6.,'gap',32,rad=.52)
            cyl(self.label+'   /   wheel nut',p-Y*4.,-Y,9.9,8.,'darksteel',6,rad=.72)
        # Press-fit splined centre cover with slender slots to receive the five forged roots.
        a,r0=grid(arc(280),L(.004,1,27))
        dist=abs(np.mod(a-r-pi/2+pi/5,2*pi/5)-pi/5)*180./pi
        outer=19.6+51.8*ease(8.6,17.4,dist)
        rr=outer*r0
        off=f-32.76-3.7*r0**5
        q=self.loc(rr,a,off)
        patch(self.label+'   /   hubcap',q,'blade',guide=-Y,cu=True,thick=3.4)
        tube(self.label+'   /   hubcap groove',q[:,-1],.83,'gap',7,True,-Y)
        cyl(self.label+'   /   centre',c-Y*(f-34.72),-Y,20.,4.5,'blade',80,rad=1.11)
        insignia.Tmark(self.label+'   /   centre T',c-Y*(f-32.03),V(-sin(r),0,cos(r)),V(cos(r),0,sin(r)),27.3,'darksteel',.94)
    def make_pair(self):
        G.group=GW+'/5'+('2' if self.rear else '1')+'   '+self.label+'   ·   Arachnid 2.0'
        root=G.root;G.parent=root
        self.uprights={}
        for sg,sd in [(-1,'L'),(1,'R')]:
            loc=self.c*V(1,-sg,1)
            self.uprights[sg]=rolling.carrier(self.label+' '+sd,loc,self.rear,sg)
        left=empty(self.label+'   /   Roll   ·   L',self.c,self.uprights[-1],'CIRCLE',.12)
        G.parent=left
        self.rubber()
        tread_parts=set(left.children)
        self.rim()
        right=empty(self.label+'   /   Roll   ·   R',flipy(self.c),self.uprights[1],'CIRCLE',.12)
        other=[]
        for child in list(left.children):
            d=child.copy();d.data=child.data;coll().objects.link(d);d.parent=right
            if child in tread_parts:other.append(d)
        right.rotation_euler[2]=pi
        rolling.contact(self.label+' L',self.c,self.uprights[-1],tread_parts)
        rolling.contact(self.label+' R',flipy(self.c),self.uprights[1],other)
        rolling.spin(left,self.rear);rolling.spin(right,self.rear,1)
        G.parent=root
    def brakes(self):
        G.group=GW+'/53   Carbon steel & hydraulics'
        for side,stage in [(-1,'L'),(1,'R')]:
            G.parent=self.uprights[side]
            c=self.c*V(1,-side,1);n=Y*side
            w=self.f;rad=167.5 if self.rear else 177.5
            key=self.label+'   '+stage+'   /   '
            ang=pi+.174 if self.rear else -.097
            dr=V(cos(ang),0,sin(ang));t=V(-sin(ang),0,cos(ang))
            def brakept(a,b,h):
                return c+A(a)[...,None]*dr+A(b)[...,None]*t+A(h)[...,None]*n
            cyl(key+'dust shield',c-n*36.,n,rad+11.,3.5,'skirt',106,rad=2.)
            disc=empty(key+'Rotating hub',c,self.uprights[side],'CIRCLE',.097)
            rolling.spin(disc,self.rear)
            G.parent=disc
            # Two friction rings held apart by cast vanes.
            for i,delta in enumerate([-12.,10.]):
                profile=[(rad-68.,-4.5),(rad-1.8,-4.5),(rad,-3.3),(rad,3.7),(rad-1.,4.8),(rad-64.,4.8),(rad-68.,3.5)]
                turn(key+'friction disc '+str(i+1),c+n*delta,n,profile,'rotor',156,True)
            ribs=[]
            for a in arc(62):
                u,v=grid(L(0.,1.,5),L(-1,1,5));a1=a+u*.086
                rr=rad-52+u*50
                ribs.append(c+P(rr*cos(a1),side*(v*6.7-1.),rr*sin(a1)))
            batch(key+'rotor cooling fins',ribs,'darksteel',thick=3.2)
            for j,r in enumerate([rad-3.7,rad-8.,rad-18.3,rad-33.,rad-58.5]):
                a=arc(187)
                tube(key+'friction line '+str(j),c+P(r*cos(a),side*14.81,r*sin(a)),.125,'darksteel',5,True,n)
            turn(key+'centre bell',c,n,[(65.,-18.),(112.,-17.),(114.,-4.),(111.,15.),(103.,16.2),(91.,31.),(84.,33.),(65.,33.)],'darksteel',106,True)
            cyl(key+'hub flange',c+n*12,n,74,38,'barrel',79,rad=3.5)
            G.parent=self.uprights[side]
            # Opposed piston casting and bridge
            taper=.91 if self.rear else 1.
            uu,vv=grid(L(-1.,1.,32),arc(34))
            r=rad-14.-uu*uu*14
            h=(1.-.48*uu**6)**.7
            q=brakept(r+powabs(cos(vv),.54)*34*h,uu*102*taper,16.+powabs(sin(vv),.5)*39*h)
            patch(key+'fixed caliper',q,'red',guide=lambda p:p-p.mean((0,1)),cv=True,cap=True,sub=1)
            pad=A([(-32,-87),(-23,-98),(18,-94),(31,-56),(34,-16),(34,38),(24,81),(14,93),(-18,90),(-33,72),(-38,33),(-39,-31)])*taper
            pad=corners(pad,11.,6)
            extrusion(key+'caliper front',brakept(rad-12.+pad[:,0],pad[:,1],49.),n*14.,'red',bevel=2.5,bs=4,weighted=False)
            for j,off in enumerate([-62.,0.,62.]):
                cyl(key+'piston casting',brakept(rad-39.,off*taper,34.),n,20.8,46.,'red',42,rad=4.5)
            for j,off in enumerate([-69.,69.]):
                p=brakept(rad-3,off*taper,63.)
                cyl(key+'retainer seat',p,n,6.8,1.7,'gap',32,rad=.35)
                cyl(key+'retainer',p+n*1.8,n,4.85,3.8,'darksteel',6,rad=.6)
                cyl(key+'socket',p+n*3.72,n,2.35,.53,'gap',6)
            def brand(u,v,d):return brakept(rad-16.-side*v,-u,63.2+d)
            insignia.letters(key+'caliper script',brand,9.3,21.,'letterwhite',.54)
            k=-1 if self.rear else 1
            path=curve([brakept(130,83*k,-22),brakept(143,138*k,-43),brakept(120,179*k,-98),brakept(101,227*k,-114),brakept(78,251*k,-180)],29)
            tube(key+'flex line',path,6.,'seal',9)
            p0=c-n*176
            cyl(key+'bearing',p0,n,63.,100.,'darksteel',42,rad=3.)
            cyl(key+'halfshaft',p0-n*216.,n,28.,398.,'barrel',41,rad=2.)
            for j in range(6):
                cyl(key+'CV boot',p0-n*(27.+j*12),n,62.-3.6*j,10.6,'seal',41,rad=4.)
            p1=p0+V(23,0,0);p2=p0+V(52,-side*90,373)
            d=norm(p2-p1)
            cyl(key+'damper',(p1+p2)*.5,d,31.,mag(p2-p1),'satin',42,rad=3.)
            a=L(0.,9.75*pi,184);b=(a/a.max())[:,None]
            spring=p1+P(58.*cos(a),58.*sin(a),0)+mix(.34,.979,b)*(p2-p1)
            tube(key+'spring',spring,8.,'barrel',9)
        G.parent=G.root
def build():
    rolling.controls()
    for rear in [False,True]:
        w=Wheel(rear);w.make_pair();w.brakes()
