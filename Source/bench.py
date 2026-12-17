"""Second row. Sculpted cushions, outboard belts and a folding twin-cup arm pad."""
from body import *
from cut import offset,chart,trimring,inset
from upholstery import stitch,rounded,rounded_skin
from upholstery import tension,puckering

def hinge():
    key='Rear armrest'
    G.root[key]=0.
    G.root.id_properties_ui(key).update(min=0.,max=1.,description='Stowed to deployed',precision=3)
    c=V(3444.,0.,695.)
    joint=empty('Centre seat   /   hinge',c,G.root,'CIRCLE',.068)
    G.parent=joint
    # Bias the top of the arm pad forward. +Z faces the recess when folded.
    def f(x,y,d=0.):
        return c+P(x-187.,y,53.8+d-.000229*y*y+3.91*(1.-(x/202.)**4))
    def g(x,y,d=0.):
        return c+P(x-187.,y,-59.5-d+.000266*y*y-3.67*(1.-(x/202.)**4))
    outer=corners([(-202.,-143.),(202.,-143.),(202.,143.),(-202.,143.)],[38.,33.,33.,38.],13,5.)
    # Surface of revolution in plan around the same rounded perimeter.
    section=[(-10.,0.),(-7.22,.008),(-4.6,.028),(-2.46,.064),(0.,.156),(1.94,.27),(2.25,.4),(1.86,.52),(.6,.73),(0.,.87),(-1.3,.94),(-4.4,.981),(-7.39,.995),(-10.,1.)]
    rings=[]
    for w,t in section:
        q=offset(outer,w);rings.append(mix(f(*q.T),g(*q.T),t))
    rings=np.stack(rings,1)
    patch('Arm pad   /   cushion return',rings,'hide',cu=True,guide=lambda p:p-p.mean(0,keepdims=True))
    tube('Arm pad   /   welt',rings[:,4,:],.87,'pipe',10,True,Z)
    for ix in [2,len(section)-3]:
        a=rings[:,ix,:];stitch('Arm pad   /   needle line',np.r_[a,a[:1]],4.6,.431)
    inset('Centre back   /   padded face',offset(outer,-9.66),g,'hide',-.033,True,False,5.)
    # A double-ended, transverse-trimmed insert in the arm surface.
    box=corners([(-136.,-54.),(86.,-54.),(86.,54.),(-136.,54.)],50.,22,4.)
    from mathutils.geometry import delaunay_2d_cdt
    # A rectangular chart beneath the soft perimeter, plus one recessed well.
    def skin():
        p,q=offset(outer,-9.85),offset(box,-.3)
        from cut import inside
        x,y=grid(L(-194.,194.,72),L(-135.,135.,53))
        pts=np.c_[x.ravel(),y.ravel()]
        pts=pts[inside(pts,offset(p,-4.))&~inside(pts,offset(q,4.))]
        v=np.concatenate((p,q,pts))
        edges=[]
        for j,k in [(0,len(p)),(len(p),len(q))]:edges.extend([(j+i,j+(i+1)%k) for i in range(k)])
        xy,_,faces,*_=delaunay_2d_cdt(v.tolist(),edges,[],0,1.e-5)
        xy=A(xy);faces=A(faces);cent=xy[faces].mean(1)
        faces=faces[inside(cent,p)&~inside(cent,q)]
        mesh('Arm pad   /   top',f(*xy.T),faces,'hide')
    skin()
    a=L(-2.544,2.544,84)
    half=np.c_[50.+42.3*cos(a),42.3*sin(a)]
    bridge=curve([half[-1],(12.,20.7),(8.,19.1),(-8.,19.1),(-12.,20.7),-half[0]],17)[1:-1]
    p=np.concatenate((half,bridge,-half,-bridge))+V(-25.,0.)
    trimring('Rear cupholders   /   surround',box,f,'satin',[(3.,-2.6),(2.9,.13),(1.,.93),(-.62,1.11),(-2.2,.63),(-3.6,-.87)],Z,False)
    tube('Rear cupholders   /   satin line',f(*offset(box,-.36).T,1.03),.84,'darksteel',11,True,Z)
    # Trimmed recess between the rounded port and the communicating wells.
    v=np.concatenate((offset(box,-1.68),p))
    from scipy.spatial import Delaunay
    from cut import inside
    tr=Delaunay(v).simplices
    tr=tr[~inside(v[tr].mean(1),p)]
    mesh('Rear cupholders   /   moulding',f(*v.T,.274),tr,'skirt',smooth=False)
    tube('Rear cupholders   /   rolled lip',f(*offset(p,.16).T,.32),1.76,'satin',12,True,Z)
    trimring('Rear cupholders   /   bowl',p,f,'dash',[(1.,.45),(.2,.47),(-.94,-.04),(-1.71,-1.97),(-2.7,-46.),(-4.1,-62.),(-6.4,-67.),(-12.,-69.)],Z,False)
    inset('Rear cupholders   /   floor',offset(p,-10.),f,'seal',-68.93,False,False,4.)
    for j in [-1,1]:
        u=arc(85)
        for w in L(21.,32.,5):
            tube('Rear cupholders   /   rib',f(j*50.-25.+w*cos(u),w*sin(u),-68.73),.52,'seal',7,True,Z)
    # Pull loop at the exposed front edge.
    px=curve([(-156.,40.,-61.),(-172.,47.,-73.),(-184.,17.,-76.),(-184.,-17.,-76.),(-172.,-47.,-73.),(-156.,-40.,-61.)],45)
    ribbon('Centre seat   /   pull loop',c+px-V(194.,0.,0.),c+px-V(179.,0.,0.),'belt',thick=1.7,bevel=.51)
    G.parent=G.root
    d=joint.driver_add('rotation_euler',1).driver;d.type='SCRIPTED'
    v=d.variables.new();v.name='fold';v.type='SINGLE_PROP';v.targets[0].id=G.root;v.targets[0].data_path='["'+key+'"]'
    d.expression='(1.0-fold)*1.87725'
    # A soft bridge runs between the fixed base and the hinge. Resolve its
    # end position into two analytic shape-key offsets around the same axis.
    v,y=grid(L(0.,1.,35),L(-139.,139.,51))
    fixed=P(3352.+.000247*y*y,y*1.051,588.)
    end=g(178.,y,.0)-c
    x0=3.1*gauss(v-.57,.133)+1.71*gauss(v-.8,.067)
    bow=sin(v*pi)*(-9.5+x0+.5*tension(v*176.,y,1.))
    coskey=P(end[:,:,0],0.,end[:,:,2])*v[:,:,None]
    sinkey=P(end[:,:,2],0.,-end[:,:,0])*v[:,:,None]
    q=mix(fixed,c+P(0.,y,0.),v[:,:,None])+coskey+P(bow,0.,sin(pi*v)*3.)
    cloth=patch('Centre seat   /   hinge apron',q,'hide',guide=-X+Z,thick=2.36,weighted=False)
    cloth.shape_key_add(name='Rest')
    for a,mode in [(coskey,'cos'),(sinkey,'sin')]:
        b=cloth.shape_key_add(name='Drape   /   '+mode,from_mix=False)
        pos=np.empty(a.shape,dtype=np.float32)
        b.data.foreach_get('co',pos.ravel())
        b.data.foreach_set('co',(pos+.001*a.astype(np.float32)).ravel())
        b.slider_min=-2.;b.slider_max=1.1
        d=b.driver_add('value').driver
        d.type='SCRIPTED'
        v=d.variables.new();v.name='fold';v.type='SINGLE_PROP';v.targets[0].id=G.root;v.targets[0].data_path='["Rear armrest"]'
        d.expression=mode+'((1.0-fold)*1.87725)'+('-1.0' if mode=='cos' else '')


def pillow(name,c,halfheight,halfwidth,depth):
    # Elliptical inner rolls flatten into the support and increase curvature
    # towards the bead. Fixings remain visible through the slot at the base.
    def surface(u,v):
        a=powabs(cos(u),.706);z=powabs(sin(u),.677)
        x=powabs(cos(v),.612)*a**.602
        y=powabs(sin(v),.698)*a**.601
        return c+P(18.9*z-depth*x+1.31*gauss(abs(v)-.847,.052),halfwidth*y*(1.-.067*z),halfheight*z)
    span=L(-pi*.5+.0015,pi*.5-.0015,56)
    t,u=grid(span,arc(130,-pi))
    q=surface(t,u)
    patch(name+'headrest   /   pad',q,'hide',cv=True,cap=True)
    for s in [-1,1]:
        a=L(-1.419,1.418,110)
        line=surface(a,s*.847)
        tube(name+'headrest   /   cord',line-X*.68,.91,'pipe',9)
        stitch(name+'headrest   /   thread',surface(a,s*.794)-X*.48,4.4,.425,'pipe')
        p=c+Y*s*61.
        cyl(name+'stem',P(p[0]+16.,p[1],1196.),Z,7.14,122.,'darksteel',29,rad=1.2)
        cyl(name+'ferrule',P(p[0]+16.,p[1],1183.),Z,14.1,9.,'satin',34,rad=1.9)
def span():
    h=st((.0,.648,27),(.648,.749,15),(.749,.899,19),(.899,1.,17),(1.,2.,32))
    return np.r_[-h[:0:-1],h[:-1]]
def cushion(j,cy,b,name):
    def seat(x,u):
        f=abs(u);a=clip(f)
        r=(x-2864.)/571.
        w=b*(1.-.041*ease(.125,0.,r))
        centre=567.+57.*(1.-r)
        i=.696
        # Seam troughs. The centre position has no raised inside bolster.
        top=centre+(8.+21.*(j!=1))*ease(.634,.912,a)
        top+=1.62*tension(x*.844,u*b,j)
        # Slight pad depression around the recessed female buckle.
        slot=cy+b*u
        for left,dx,r in ((-197.,3253.,58.),(208.,3253.,37.)):
            top-=18.*gauss(x-dx,41.)*gauss(slot-left,r)
        top-=4.17*gauss((a-i)*w,3.9)+1.37*gauss((a-i)*w,12.)
        top+=.675*puckering(x,(a-i)*w,2*j-1)
        top-=57.4*(1.-sqrt(np.maximum(0.,1.-a**9)))
        top-=4.65*gauss(x-2988.,4.5)*ease(.752,.666,a)
        theta=pi*.5*clip(f-1.)
        core=524.
        z=mix(top,464.+6.5*gauss(x-3097.,134.),sin(theta))
        g=(np.maximum(.00001,1.-np.maximum(0.,(2923.-x)/59.)**2)*np.maximum(.00001,1.-np.maximum(0.,(x-3364.)/71.)**2))**.351
        y=sign(u)*w*a*cos(theta)*(1.+.369*sin(theta)**2)
        return P(x,cy+y*(.896+.104*g),core+(z-core)*g)
    x=st((2864.081,2924.,26),(2924.,2976.,13),(2976.,3001.,19),(3001.,3319.,52),(3319.,3434.9,29))
    a,u=grid(x,span())
    q=seat(a,u)
    i=(u[:-1]+np.roll(u[:-1],-1,axis=1))*.5;i[:,-1]=2.
    mat=np.where((abs(i)<.696)&(a[:-1]>2988.)&(j!=1),0,1)
    rounded_skin(name+'cushion',q,mat,['ventZ','hide'])
    for sg in [-1.,1.]:
        tube(name+'squab   /   welt',seat(x,.696*sg)+Z*1.6,1.26,'pipe',9)
        stitch(name+'squab   /   needle',seat(x,.727*sg)+Z*.7,4.61,.486,'pipe')
        stitch(name+'squab   /   perimeter',seat(x,.946*sg)+Z*.63,4.34,.428,'pipe')
    a=L(-.69,.69,84)
    tube(name+'knee break',seat(2988.,a)+Z*1.67,1.19,'pipe',8)
    rounded(name+'riser',[3153.,cy,437.],Z,X,b*1.963,513.,135.,48.,'dash')


def back(sg,cy,b,name):
    def face(z,u):
        f=abs(u);a=clip(f)
        w=b*(1.-.034*ease(1082.,1195.,z)-.018*ease(632.,548.,z))
        centre=3362.+.322*(z-570.)-19.*gauss(z-709.,84.)+7.*gauss(z-1020.,97.)
        # The outer bolster is deeper than its mate, and ends below the headrest.
        h=.688
        d=(a-h)*w
        wing=(39.+10.*sg*sign(u))*fairstep(.575,.923,a)*gauss(z-903.,274.)
        face=centre-wing-8.*a*a
        face+=49.*(1.-sqrt(np.maximum(0.,1.-a**10)))
        face+=2.63*gauss(d,3.37)+1.49*gauss(d,11.35)
        face+=.881*puckering(z,d,sg)+1.17*tension(z,sg*u*w,sg)
        face+=ease(.755,.663,a)*(3.72*gauss(z-922.,3.96)+1.08*gauss(z-922.,9.04))
        face+=3.94*gauss(z-1115.,3.56)+1.41*gauss(z-1115.,10.4)
        face-=5.3*gauss(a,.549)*gauss(z-741.,138.)
        alpha=pi*.5*clip(f-1.)
        shell=centre+134.+2.*a*a
        x=mix(face,shell,sin(alpha))
        g=(np.maximum(.00001,1.-np.maximum(0.,(605.-z)/67.)**2)*np.maximum(.00001,1.-np.maximum(0.,(z-1144.)/51.)**2))**.391
        y=w*sign(u)*a*cos(alpha)*(1.+.355*sin(alpha)**2)
        return P(centre+61.+(x-centre-61.)*g,cy+y*(.891+.109*g),z)
    z=st((538.1,604.,18),(604.,908.,66),(908.,937.,18),(937.,1101.,39),(1101.,1132.,19),(1132.,1194.96,33))
    h,u=grid(z,span())
    p=face(h,u)
    i=.5*(u[:-1]+np.roll(u[:-1],-1,axis=1));i[:,-1]=2.
    mat=np.where((abs(i)<.688)&(h[:-1]<1115.),0,np.where(abs(i)>1.56,2,1))
    rounded_skin(name+'sculpted back',p,mat,['ventX','hide','carpet'])
    for s in [-1.,1.]:
        zs=L(557.,1115.,187)
        tube(name+'back   /   seam roll',face(zs,s*.688)-X*1.77,1.34,'pipe',11)
        stitch(name+'back   /   fell',face(zs,s*.717)-X*.57,4.63,.459,'pipe')
        stitch(name+'back   /   side profile',face(z,s*.943)-X*.52,4.72,.431,'pipe')
        tube(name+'back   /   perimeter',face(z,s*1.56)+s*Y*.54,1.48,'belt',10)
    for ht,span_u in ((922.,.688),(1115.,1.06)):
        u=L(-span_u,span_u,148)
        tube(name+'back   /   transverse',face(ht,u)-X*2.23,1.21,'pipe',11)
        if ht>1000.:stitch(name+'back   /   transverse stitch',face(ht+5.3,u)-X*.83,4.74,.433)
    # Webbing floats clear of the pad on a gently twisting ruled surface.
    z=L(590.,1150.,114)
    f=face(z,sg*.779)
    f[:,0]-=26.+19.*gauss(z-932.,233.)
    nodes=np.vstack(((3292.,sg*624.,543.),f[::7],f[-1],(3545.,sg*597.,1196.),(3612.,sg*590.,1223.),(3681.,sg*583.,1235.)))
    p=curve(nodes,166)
    belt(name+'webbing',p,sg*.361)
    cyl(name+'latch stud',p[60]-X*.9,X,4.2,2.2,'skirt',27,rad=.43)
    rounded(name+'retractor',p[-2],-X+.818*Z,Z,74.,58.,37.,13.,'trim')
    # ISOFIX locator with a raised ring and small inlaid seat glyph.
    from cabin import plane
    for side in (-1.,1.):
        uv=face(632.,side*.621)
        u=plane(uv-X*1.69,-Y,Z+X*.25)
        cyl(name+'locator',uv-X*1.85,-X+Z*.25,10.7,4.14,'skirt',33,rad=1.37)
        t=arc(43)
        tube(name+'locator   /   ring',u(8.18*cos(t),8.18*sin(t),2.36),.47,'pipe',8,True,X)
        tube(name+'locator   /   seat',u(V(-4.,-1.7,4.3),V(4.7,-4.4,-4.4),2.47),.52,'pipe',7)
        tube(name+'locator   /   base',u(V(-1.3,.26,4.46),V(1.06,-1.84,-1.84),2.5),.8,'pipe',7)
        cyl(name+'locator   /   icon',u(-.52,3.79,2.43),-X+Z*.25,1.56,.76,'pipe',14,rad=.15)

def belt(name,p,angle):
    w=L(-1.,1.,13)
    tangent=norm(derv(p));broad=norm(cross(tangent,X))
    a=angle*gauss(p[:,2]-932.,225.)
    direct=broad*cos(a[:,None])+cross(broad,tangent)*sin(a[:,None])
    q=p[:,None,:]+direct[:,None,:]*w[None,:,None]*23.14
    q+=.641*X*(w[None,:,None]**2)
    patch(name,q,'belt',guide=-X,thick=1.48,bevel=.37,weighted=False)
    for col in [0,-1]:
        tube(name+'   /   selvedge',q[:,col,:],.596,'belt',8)

def centre(name):
    ax=norm(-X+.317*Z);z=norm(Z+.317*X)
    # Lower, upper and side pads form a real aperture for the hinge.
    def axis(h):return V(3387.+.3165*(h-695.),0.,h)
    rounded(name+'well',axis(864.)-ax*136.,ax,z,369.,617.,32.,19.,'carpet')
    rounded(name+'base',axis(555.)-ax*51.,ax,z,374.,111.,109.,24.,'hide',4.22)
    rounded(name+'crown',axis(1145.)-ax*62.,ax,z,376.,121.,135.,32.,'hide',4.8)
    for sg in [-1.,1.]:
        rounded(name+'fillet',axis(842.)-ax*49.+sg*168.5*Y,ax,z,41.,554.,95.,15.,'hide',2.)
        tube(name+'fillet   /   needle',axis(852.)+ax*1.6+sg*158.*Y+z*L(-238.,223.,80)[:,None],.587,'pipe',8)
    p=curve([(3335.,171.,553.),(3357.,171.,676.),(3401.,171.,810.),(3463.,171.,1007.),(3499.,171.,1144.),(3526.,171.,1199.),(3599.,171.,1207.),(3673.,168.,1174.)],154)
    belt(name+'centre webbing',p,.0)
    hinge()

def catches():
    for cy,count in [(-199.,2),(206.,1)]:
        pivot=V(3254.,cy,590.)
        # Padded edge of the pocket with recessed sockets.
        u=arc(116);s=powabs(cos(u),.487);t=powabs(sin(u),.487)
        p=pivot+P(32.*s,(4.3+count*26.)*t,0.)
        tube('Second row   /   buckle piping',p,2.82,'trim',11,True,Z)
        rect_solid('Second row   /   receiver',pivot-Z*16.,[66.,13.+count*52.,39.],'trim',9.,bs=6)
        for j in range(count):
            c=pivot+Y*(j-(count-1)*.5)*52.
            r=Euler((0,-.26,0)).to_matrix()
            rect_solid('Second row   /   buckle',c+X*5.-Z*10.,[41.,47.,62.],'skirt',6.73,bs=6,rot=r)
            rect_solid('Second row   /   slot',c-X*2.+Z*19.,[32.,37.,9.],'gap',2.86,bs=5,rot=r)
            rect_solid('Second row   /   release',c-X*11.+Z*22.,[14.,34.,10.],'red',3.42,bs=5,rot=r)

def build():
    G.group=GI+'/62   Rear seats'
    for j,(cy,b) in enumerate([(-425.,231.),(0.,190.),(425.,231.)]):
        name='Second row   /   '+['L','Centre','R'][j]+'   /   '
        cushion(j,cy,b,name)
        if j!=1:
            back(sign(cy),cy,b,name)
            pillow(name,V(3567.,cy,1275.),83.,121.,76.)
        else:
            centre(name)
            pillow(name,V(3541.,0.,1255.),66.,111.,73.)
    # Carpeted returns behind the folding cuts, visible at oblique angles.
    h=norm(-X+.317*Z)
    for sg in [-1.,1.]:
        rounded('Second row   /   edge return',V(3573.,sg*192.,885.),h,Z,81.,605.,28.,12.,'carpet')
    catches()
    rect_solid('Parcel shelf',[4085.,0.,900.],[867.,1366.,47.],'carpet',19.)
    rect_solid('Luggage   /   boot liner',[4049.,0.,522.],[1106.,1295.,101.],'carpet',36.)
