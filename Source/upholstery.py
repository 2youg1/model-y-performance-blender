"""Soft trim. Stitched, ventilated two-tone Performance seats and rear bench."""
from body import *
import finishes,insignia,hide
from cut import *
# The shoulder shell wraps over the protruding lumbar bolster. Two different
# seams terminate in the small saddle between the panels.
def shoulder_joint(z):
    hinge=insert(z)+4.65
    return mix(hinge,.934*shoulder(z)-1.7,ease(992.,1091.,z))
def edge_line(z):
    # Continuous panel edge from the lower piping into the trimmed shoulder.
    edge=shoulder(z)*(.886+.007*gauss(z-851.,77.))
    return mix(edge,shoulder_joint(z),ease(926.,1002.,z))
def tension(x,y,sg):
    # Small non-periodic changes of tension left by forming and stitching.
    h=.284*sin(.03217*x+.025*y+.54*sg)*cos(.018*y-.041*x)
    h+=.143*sin(.071*y-.11*x-.849*sg)*sin(.061*y+.024*x)
    h+=.062*cos(.123*x+.183*y+.926*sg)*cos(.174*y-.069*x)
    return h
def puckering(s,d,phase):
    r=np.sqrt(d*d+.04)
    x=s+.322*d+1.8*sin(s*.106)*phase+.091*d*sin(.114*s)
    return (gauss(r,15.)*(.348*cos(x*.27+.11*sin(d*.119))+.146*cos(x*.75+phase)+.112*cos(x*1.41))
            +.193*cos(x*.134+.56*phase)*gauss(r,28.3))

def stitch(name,path,step=5.15,r=.45,mat='stitch'):
    pts=A(path);ds=np.r_[0,mag(np.diff(pts,axis=0)).cumsum()]
    n=int(ds[-1]/step)
    if n<1 or np.min(np.diff(ds))<1.e-7:return None
    ts=(np.arange(n)[:,None]+V(.03,.18,.76,.87))*step
    arr=CubicSpline(ds,pts)(ts)
    # diamond-section thread with a little crown
    d=norm(derv(arr,1))
    b=np.roll(np.eye(3)[np.argmin(abs(d),-1)],0,axis=-1)
    a=norm(cross(d,b));b=cross(d,a)
    phi=arc(5)
    grids=arr[:,:,None,:]+V(.42,1.,1.,.42)[None,:,None,None]*r*(cos(phi)[None,None,:,None]*a[:,:,None,:]+sin(phi)[None,None,:,None]*b[:,:,None,:])
    f=(gridface(4,5,False,True)[None,:,:]+np.arange(n)[:,None,None]*20).reshape(-1,4)
    return mesh(name,grids,f,mat,reverse=True)
def rounded(name,c,ax,up,w,h,depth,r,m,bulge=0,seat=False):
    # A cushion with smoothly rounded perimeter, constant curvature on both faces.
    d=norm(A(ax));z=norm(A(up)-d*dot(A(up),d));y=cross(z,d)
    p=corners([(-w*.5,-h*.5),(w*.5,-h*.5),(w*.5,h*.5),(-w*.5,h*.5)],r,10,max(9.,w/13))
    if seat:
        p[:,0]*=1.-.12*ease(0.,h*.5,p[:,1])-.07*ease(-h*.35,-h*.5,p[:,1])
    pt=A([(.1,-.49),(.74,-.485),(.93,-.425),(.989,-.31),(1.,-.09),(.998,.17),(.965,.32),(.912,.396),(.792,.444),(.51,.486),(.18,.50),(.014,.5)])
    xy=p[None,:,:]*pt[:,0,None,None]
    q=A(c)+y*xy[:,:,0,None]+z*xy[:,:,1,None]+depth*d*pt[:,1,None,None]
    q+=bulge*d*gauss(xy[:,:,0,None],w*.41)*smooth(pt[:,1,None,None]+.2)
    return patch(name,q,m,cv=True,cap=True,reverse=True)
# Transverse contour and fore-aft rake are independent station curves. Shared
# vertices carry the grey insert, sculpted bolster, edge roll and rear shell.
spine=spl([(487,2450),(560,2467),(652,2482),(734,2489),(834,2526),(945,2572),
           (1054,2607),(1160,2637),(1250,2660),(1351,2690),(1472,2734)])
shoulder=spl([(500,204),(610,242),(712,259),(812,264),(921,249),(984,245),(1033,253),
              (1097,251),(1147,227),(1210,168),(1261,137),(1341,118),(1417,101),(1472,81)])
insert=spl([(495,119),(625,146),(787,155),(899,153),(958,166),(994,175),(1043,153),
            (1115,123),(1152,107.4),(1190,89),(1252,71),(1360,61),(1472,44)])
reach=spl([(493,45),(590,95),(714,154),(815,157),(899,118),(950,79),(987,57),(1047,39),
           (1114,35),(1181,32),(1254,28),(1360,16),(1472,8)])
def rootcap(x):
    return sqrt(np.maximum(1.e-9,1.-np.maximum(0.,x)**2))
def crown(z):
    return (rootcap((z-1408.)/56.)*rootcap((526.-z)/34.))**.793
def seat_slides(s):
    key=('Driver' if s<0 else 'Passenger')+'   /   seat slide mm'
    G.root[key]=0.
    G.root.id_properties_ui(key).update(min=-135.,max=115.,soft_min=-115.,soft_max=79.,description='Fore and aft position, in mm',precision=2)
    ctrl=empty(key,O,G.root,'ARROWS',.086)
    f=ctrl.driver_add('location',0);d=f.driver;d.type='SCRIPTED'
    v=d.variables.new();v.name='slide';v.type='SINGLE_PROP'
    v.targets[0].id=G.root;v.targets[0].data_path='["'+key+'"]'
    d.expression='slide * 0.001'
    return ctrl
def hinge_axis(bucket,parent):
    # Backrest rotation is independent of the cushion and its adjustment rail.
    key=bucket.name+'recline deg'
    G.root[key]=0.
    G.root.id_properties_ui(key).update(min=-4.,max=6.,default=0.,description='Backrest tilt relative to the nominal position',precision=2)
    joint=empty(key,V(2487.+bucket.rest,bucket.cy,604.),parent,'CIRCLE',.065)
    f=joint.driver_add('rotation_euler',1);d=f.driver;d.type='SCRIPTED'
    v=d.variables.new();v.name='rake';v.type='SINGLE_PROP'
    v.targets[0].id=G.root;v.targets[0].data_path='["'+key+'"]'
    d.expression='rake * 0.0174532925199433'
    return joint
def rounded_skin(name,q,indices,mats):
    # Packed, continuously welded sections. Each end is capped by a polar fan.
    n,m=q.shape[:2];f=gridface(n,m,cv=True)
    verts=q.reshape(-1,3)
    faces=f.tolist()
    faces.extend([list(range(m)),list(range(n*m-1,(n-1)*m-1,-1))])
    ob=mesh(name,verts,faces,mats,matids=np.r_[indices.ravel(),1,1])
    return hide.pattern(ob,q)
def index_width(z,h):
    # A separate vertex row follows each turn-in and the compound piping.
    i=insert(z);w=shoulder(z);v=edge_line(z)
    t=np.interp(h,[0.,.91,1.],[0.,.965,1.])
    p=np.interp(h,[1.,1.08,1.58,1.65],[0.,.056,.937,1.])
    r=np.interp(h,[1.65,1.73,2.],[0.,.09,1.])
    return np.where(h<=1.,i*t,np.where(h<=1.65,mix(i,v,p),mix(v,.939*w,r)))
class Bucket:
    def __init__(self,side):
        self.side=side;self.cy=395.*side
        self.name=['Driver','Passenger'][int(side>0)]+'   /   '
        self.rest=0. if side<0 else 18.
    def field(self,y,z):
        # Front face before the top roll, lateral unsigned distance from centre.
        w=shoulder(z);i=insert(z)
        s=abs(y)/w
        fold=reach(z)*fairstep(i-29.+15.*ease(1149.,1187.,z),w*.886,abs(y))
        dome=19.4+6.6*gauss(z-814.,137.)
        h=spine(z)-dome*s*s-fold+55.*(1.-sqrt(np.maximum(0,1.-s**9)))
        # Shallow tension troughs and the inflated panel on either side.
        vi=(abs(y)-i)
        top=1-ease(1151.,1166.,z)
        h+=top*(1.46*gauss(vi,2.15)+.92*gauss(vi,8.06))
        h+=tension(y,z,self.side)+.714*puckering(z,vi,self.side)*top
        # Cover compression and fine strain waves inside the concave shoulder joint.
        e=abs(y)-edge_line(z)
        h+=1.82*gauss(e,2.39)+1.15*gauss(e,7.26)+.775*puckering(z,e,self.side)
        h+=ease(i+1.,i+33.,abs(y))*(3.86*gauss(z-987.+.185*(abs(y)-i),17.54))
        h+=top*.57*gauss(vi,29.)*sin(.124*z+.049*y+.0067*vi*vi)*gauss(z-884.,257.)
        h-=top*(5.24*gauss(z-1009.,147.)+7.32*gauss(z-741.,132.))*gauss(y,i*.826)
        h+=ease(8.,-4.,vi)*(2.39*gauss(z-903.,2.22)+.94*gauss(z-903.,8.32)+.57*puckering(y,z-903.,self.side))
        h+=ease(1002.,959.,z)*(1.26*gauss((abs(y)-w*.945),2.33)+.84*gauss((abs(y)-w*.945),6.21))
        # A clean, recessed seat for the aluminium inlay.
        b=clip((z-1152.)/37.)
        hw=108.*(1.-.217*b*(.26+.74*b))
        rx=abs(y)-hw+7.;ry=abs(z-1170.5)-11.5
        outside=np.hypot(np.maximum(rx,0.),np.maximum(ry,0.))+np.minimum(np.maximum(rx,ry),0.)-7.
        support=spine(z)+5.61-.000152*y*y
        h=mix(h,support,gauss(np.maximum(outside-1.3,0.),10.76))
        return h
    def front(self,y,z,d=0):
        f=crown(z)
        c=spine(z)+35.
        h=c+(self.field(y,z)-c)*f-d
        return P(h+self.rest,self.cy+y*f,z)
    def rear(self,z,u):
        c=spine(z)+35.
        f=crown(z)
        rad=shoulder(z)
        x=self.field(rad,z)
        r=spine(z)+98.-13*gauss(z-774.,121.)+19.5*gauss(z-1030.,161.)-19.*ease(1270.,1446.,z)
        a=abs(u)
        yy=rad*cos(a)*(1.+(.243+.150*gauss(z-843.,261.))*sin(a)**2)
        x=mix(x,r,sin(a))
        return P(c+self.rest+(x-c)*f,self.cy+yy*sign(u)*f,z)
    def map(self,z,u):
        # 0–1 perforation zone  •  1–2 wing  •  2–3 turn  •  3–4 piping  •  4–5 shell
        a=abs(u)
        edge=shoulder(z)
        y=np.where(a<2.,index_width(z,np.minimum(a,2.)),edge*cos(.3511*np.maximum(0.,3.-a)))
        face=self.front(sign(u)*np.minimum(y,edge),z)
        theta=.363-.278*gauss(z-960.,65.)-.098*gauss(z-812.,200.)+.077*gauss(z-1305,102.)
        v=np.where(a<4.,np.maximum(a-3.,0.)*theta,theta+(a-4.)*(pi/2-theta))
        back=self.rear(z,np.maximum(v,1.e-9)*np.where(u<0,-1.,1.))
        return np.where((a<=3.)[...,None],face,back)
    def panel(self):
        key=self.name
        z=st((492.01,516.,11),(516.,600.,13),(600.,878.,75),(878.,925.,36),(925.,1019.,65),(1019.,1146.,46),
             (1146.,1169.,15),(1169.,1375.,41),(1375.,1453.,24),(1453.,1463.96,20))
        h=st((0.,.91,29),(.91,1.,6),(1.,1.08,6),(1.08,1.58,32),(1.58,1.65,8),(1.65,1.73,7),(1.73,2.,23),(2.,3.,21),(3.,4.,11),(4.,5.,29))
        z,u=grid(z,np.r_[-h[:0:-1],h[:-1]])
        pts=self.map(z,u)
        mid=(u[:-1]+np.roll(u[:-1],-1,axis=1))*.5
        mid[:,-1]=5.
        zi=(z[:-1]+z[1:])*.5
        vent=((abs(mid)<1.)&(zi<1152.))|((abs(mid)<1.65)&(zi<990.))
        m=np.where(abs(mid)>4.,2,np.where(vent,0,1))
        rounded_skin(key+'sculpted sport back',pts,m,['ventX','hide','shell'])
        # Full-height turn-in line with a regular stitch pitch. Threads follow
        # the same metric surface used by the sewn cover, even at the wing tip.
        for sg in [-1.,1.]:
            z=L(981.2,1452.,284)
            edge=edge_line(z)
            p=self.front(sg*edge,z,1.87)
            tube(key+'shoulder   /   wrapped welt',p,1.18,'pipe',12)
            stitch(key+'shoulder   /   needle marks',self.front(sg*(edge+3.85),z,.12),4.72,.585,'underthread')
            stitch(key+'shoulder   /   thread',self.front(sg*(edge+3.85),z,.492),4.72,.409,'pipe')
            z=L(554.,982.,329)
            edge=edge_line(z)
            # The two beads meet inside the recessed throat.
            amp=.18+.82*ease(982.,957.,z)
            tube(key+'side bolster   /   graphite piping',self.front(sg*edge,z,2.35),1.41*amp,'seatseam',14)
            stitch(key+'side bolster   /   fell',self.front(sg*(edge+4.24),z,.29),4.45,.442,'pipe')
            stitch(key+'side bolster   /   outer seam',self.front(sg*shoulder(z)*.952,z,.31),4.45,.422,'underthread')
            z=L(584.,1153.,271);y=insert(z)*sg
            tube(key+'inset   /   seam',self.front(y,z,.52),.686,'pipe',10)
            stitch(key+'inset   /   top stitch',self.front(y+sg*3.85,z,.32),4.47,.422)
            z=L(556.,1457.,215)
            p=self.map(z,sg*4.)+sg*.36*Y
            tube(key+'rear welt',p,1.29,'seatseam',11)
            zz=L(696,968,85)
            stitch(key+'outer wrap',self.map(zz,sg*4.077)+sg*.48*Y,4.7,.48,'belt')
        yy=L(-insert(903.),insert(903.),152)
        tube(key+'lumbar   /   hem',self.front(yy,903.,2.07),.83,'underthread',10)
        u=L(-1,1,120)
        zz=1161.-136.*abs(u)**1.78
        uu=np.where(u<0,-5.-u,5.-u)
        tube(key+'rear   /   shoulder cut',self.map(zz,uu)+X*.46,1.89,'gap',12)
        self.nape();self.plaque()
    def nape(self):
        key=self.name
        # Tapered, rounded head pad and its twin saddle seams.
        def n(t,u):
            s=powabs(sin(t),.737);a=powabs(cos(t),.731)
            z=1355.+s*104.7
            w=(88.-1.7*s+1.*cos(2.32*s))*a**(.526+.136*s)
            x=spine(z)-16.-(47.-3.*s)*a**(.507+.128*s)*powabs(cos(u),.656)+.61*tension(u*91.,z,self.side)
            x+=1.98*gauss(abs(u)-.747,.041)
            return P(x+self.rest,self.cy+w*powabs(sin(u),.706),z)
        t,u=grid(L(-pi*.5+.0011,pi*.5-.0011,64),arc(132,-pi))
        q=n(t,u)
        patch(key+'bolstered head pad',q,'hide',cv=True,cap=True)
        for sg in [-1,1]:
            t=L(-1.448,1.508,193)
            tube(key+'nape   /   edge line',n(t,.747*sg)-X*1.42,1.18,'pipe',12)
            stitch(key+'nape   /   recessed needle',n(t,.679*sg)-X*.25,4.11,.678,'underthread')
            for i,v in enumerate([.679,.814]):
                stitch(key+'nape   /   saddle stitch '+str(i),n(t,v*sg)-X*.44,4.11,.478)
    def plaque(self):
        # Gently trapezoidal plaque above the centre insert. Wrap along both
        # principal curvatures instead of intersecting a planar badge.
        def fit(a,b,d):
            top=clip((b+18.5)/37.)
            y=-a*(1.-.217*top*(.26+.74*top))
            z=1170.5+b
            return P(spine(z)+5.34-.000152*y*y+self.rest-d,self.cy+y,z)
        key=self.name+'velocity plaque'
        insignia.speed(key,fit,216.,37.,'ink','inlay','engraving',True)
        q=corners([(-108.,-18.5),(108.,-18.5),(108.,18.5),(-108.,18.5)],[5.,5.,14.,14.],11,3.8)
        tube(key+'   /   welt',fit(q[:,0],q[:,1],.89),.84,'seatseam',10,True,X)
    def pad(self,x,u):
        a=abs(u);w=254.+5.5*gauss(x-2173.,153.)-17.*ease(2057.,1956.,x)-12.*ease(2370.,2490.,x)
        f=(rootcap((2016.-x)/67.)*rootcap((x-2417.)/84.))**.704
        i=163.-6.*gauss(x-2149.,195.)+8.*ease(2314.,2486.,x)
        # Cover layout, measured directly on the rolled front section.
        y=np.interp(a,[0.,.915,1.,1.102,1.83,2.,3.],[0.,.957,1.,1.045,1.871,1.965,2.])
        y=np.where(a<=1.,y*i,i+(w-i)*(y-1.))
        s=y/w
        base=574.+49.*ease(2465.,1996.,x)
        upper=base+16.*s*s
        wing=(23.+79.*gauss(x-2218.,197.))*fairstep(i-24.,.901*w,y)
        wing*=ease(1936.,2041.,x)
        upper+=wing+4.98*gauss(x-2151.,168.)*gauss(y,109.)
        upper-=63.*(1.-sqrt(np.maximum(0.,1.-s**9)))
        upper-=1.94*gauss(y-i,2.31)+2.14*gauss(y-i,9.91)
        upper+=.91*tension(x,y*sign(u),self.side)+.884*puckering(x,y-i,self.side)
        upper+=.72*puckering(x,y-w*.922,self.side)
        upper-=2.6*gauss(y-w*.922,2.63)+1.3*gauss(y-w*.92,9.83)
        upper-=ease(i+14.,i-1.,y)*(12.56*gauss(x-2060.,3.91)+3.83*gauss(x-2060.,16.))
        top=519.+f*(upper-519.)
        # Roll through the side before returning under the cushion.
        bottom=468.+7.44*gauss(x-2192.,165.)
        theta=clip(a-3.)*(pi*.5)
        z=np.where(a<3.,top,mix(top,519.+f*(bottom-519.),sin(theta)))
        y=y*sign(u)*cos(theta)*(1.+.371*sin(theta)**2)*(.714+.286*f)
        x=x+17.54*ease(2061.,1953.,x)*ease(142.,176.,abs(y))
        return P(x+self.rest,self.cy+y,z)
    def pan(self):
        key=self.name
        xs=st((1949.05,1965.,13),(1965.,2047.,23),(2047.,2073.,23),(2073.,2394.,76),(2394.,2481.,22),(2481.,2500.9,18))
        h=st((0.,.915,23),(.915,1.,6),(1.,1.102,6),(1.102,1.83,22),(1.83,2.,8),(2.,3.,13),(3.,4.,29))
        x,u=grid(xs,np.r_[-h[:0:-1],h[:-1]])
        pts=self.pad(x,u)
        mid=.5*(u[:-1]+np.roll(u[:-1],-1,axis=1));mid[:,-1]=4.
        ix=np.where(abs(mid)<1.,0,1)
        rounded_skin(key+'ventilated seat cushion',pts,ix,['ventZ','hide'])
        for sg in [-1.,1.]:
            x=L(1949.5,2434.,272)
            tube(key+'thigh welt',self.pad(x,sg)+Z*1.04,.945,'pipe',12)
            w=254.+5.5*gauss(x-2173.,153.)-17.*ease(2057.,1956.,x)-12.*ease(2370.,2490.,x)
            i=163.-6.*gauss(x-2149.,195.)+8.*ease(2314.,2486.,x)
            u=(w*.922-i)/(w-i)+1.
            u=np.interp(u,[1.,1.045,1.871,1.965,2.],[1.,1.102,1.83,2.,3.])
            tube(key+'bolster   /   graphite piping',self.pad(x,sg*u)+Z*1.56,1.51,'seatseam',14)
            stitch(key+'bolster   /   companion line',self.pad(x,sg*(u+.057))+Z*.54,4.42,.412,'pipe')
            stitch(key+'thigh seam',self.pad(x,sg*1.085)+Z*.51,4.3,.48)
            stitch(key+'cushion edge',self.pad(x,sg*2.13)+Z*.59+Y*sg*.41,4.5,.48)
            x=L(1979.,2447.,140)
            tube(key+'base seal',self.pad(x,3.118*sg)+Y*sg*.85,1.46,'pipe',12)
        u=L(-.986,.986,88)
        tube(key+'extension   /   seam',self.pad(2060.,u)+Z*2.84,2.1,'seatseam',12)
        for s in [-1.,1.]:
            stitch(key+'extension   /   thread',self.pad(2060.+s*9.8,u)+Z*.26,4.15,.415)
        # Rails, power adjustment trim, and recess around the switch plate.
        dx=self.rest
        rect_solid(key+'plinth',[2230.+dx,self.cy,437.],[498.,491.,122.],'dash',34.,bs=8)
        for sg in [-1.,1.]:
            for j,y in enumerate([154.,169.]):
                support=G.parent
                if not j:G.parent=G.root
                rect_solid(key+'slide',[2152.+j*dx,self.cy+y*sg,373.+21.*j],[638.-j*94.,43.,27.],'barrel' if j else 'skirt',6.)
                G.parent=support
        sg=self.side;sy=self.cy+245.*sg
        rect_solid(key+'adjuster   /   bezel',[2243.+dx,sy,451.],[339.,13.,91.],'trim',6.,bs=5)
        for j,(loc,dims) in enumerate([((2140.+dx,sy+sg*4.,454.),(92,22,24)),((2254.+dx,sy+sg*4.,455.),(24,24,61))]):
            rect_solid(key+'adjuster '+str(j),loc,dims,'satin',7.,rot=(0,.25*j,0))
        cyl(key+'lumbar switch',[2334.+dx,sy+sg*8.,455.],Y,22.,20.,'satin',45,rad=4.)
        cyl(key+'lumbar switch   /   insert',[2334.+dx,sy+sg*16.,455.],Y,12.,6.,'trim',45,rad=2.)
        # Tongue slot, reveal and red release button.
        p=V(2287.+dx,self.cy-self.side*239.,671.)
        r=Euler((0,-.468,0)).to_matrix()
        rect_solid(key+'belt catch',p,[54.,34.,106.],'trim',7.,rot=r)
        rect_solid(key+'belt catch   /   slot',p+V(-21.,0.,46.),[41.,25.,12.],'gap',3.,rot=r)
        rect_solid(key+'belt catch   /   release',p+V(-31.5,0.,47.),[18.,28.,12.],'red',3.,rot=r)
def build():
    G.group=GI+'/61   Front seats'
    finishes.pbr('seatseam','07   /   Seam shadow',(.025,.025,.026),0,.54)
    finishes.pbr('ink','07   /   Black chrome emblem',(.012,.013,.019),.58,.227,.56,.099)
    finishes.pbr('engraving','07   /   Engraved lines',(.353,.381,.418),.684,.268,.292,.165)
    finishes.pbr('underthread','07   /   Needle shadow',(.162,.147,.132),0,.714,spec=.136)
    finishes.pbr('foil','07   /   Cut alloy',(.961,.967,.982),.66,.152,.52,.073)
    for s in [-1,1]:
        ctrl=seat_slides(s)
        a=Bucket(s)
        G.parent=hinge_axis(a,ctrl)
        a.panel()
        G.parent=ctrl
        a.pan()
        G.parent=G.root
    import bench
    bench.build()
