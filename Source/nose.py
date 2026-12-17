"""Performance fascia, lamps and cooling pack."""
from deck import *
from cut import *
OUT=1092.
def line(u):
    a=abs(u)
    return np.where((a<=538)[...,None],hood(0.,a/538),wing_front(clip((a-538)/554)))*P(1,sign(u),1)
def rollx(u):
    return 1.-ease(568,1115,abs(u))
def outnorm(u):
    a=abs(u)
    ang=.258*(a/538)+.91*clip((a-538)/554)**1.27
    return P(-cos(ang),sign(u)*sin(ang),0)
def lampdrop(u):
    a=abs(u)
    return 30.25+26.2*ease(454,966,a)+6.12*ease(524,700,a)*ease(1028,773,a)
def upper(u):
    a=abs(u)
    return line(a)[...,2]-lampdrop(a)*np.interp(clip((1092.-a)/89.),.79*L(0,1,151)**.93+.21*L(0,1,151)**3.4,L(0,1,151))
def xfront(z):
    return 395.+(START-395.)*ease(304.,C(START),z)**1.28
def cheekbase(w):
    return mix(257.,sill(XF-450.),w)
def extension(a,z):
    # Connect the light tuck to the front arch, following the bumper cut.
    w=clip((a-OUT)/148.)
    zz=mix(cheekbase(1.),zfore(CHEEK),clip((z-cheekbase(w))/(cheek_z(w)-cheekbase(w))))
    xx=opening_x(XF,zz,-1.)
    x=mix(xfront(z),xx,w)
    return side(x,z)
minZ=pch([(0.,391.),(295,389),(448,385),(495,382),(523,379),(542,366),(566,336),(605,279),(622,263),(641,257),(762,255),(930,256),(1092,257.)])
def chin(u):
    return minZ(np.minimum(abs(u),OUT))
def zedge(u):
    return 401-13*ease(236,576,abs(u))+64*ease(578,1014,abs(u))
dx=spl([(160,-46),(214,-49),(280,-47),(335,-45),(374,-43),(394,-43),(403,-41),(415,-31),(430,-22),(454,-16.5),(508,-14),(580,-13),(645,-13),(682,-11),(705,-6),(715,0),(759,5)])
def face(u,z,off=0.):
    u,z=np.broadcast_arrays(u,z)
    a=np.minimum(abs(u),OUT);h=line(a);dz=h[...,2]-z
    k=ease(522,674,z)
    e=zedge(a)
    zq=z+mix(401-e,710-h[...,2],k)
    x0=h[...,0]+dx(zq)*rollx(a)
    # A continuous undercut from the cooling aperture to each deflector.
    feather=ease(475,754,a)*ease(1028,930,a)
    x=x0+feather*(11.8*gauss(z-e-66,65)+20.*ease(e,e-57,z))
    x+=ease(421,704,a)*ease(1040,795,a)*9.1*ease(e+3,e-15,z)
    x+=ease(644,1092,a)*(xfront(z)-START)
    x=mix(h[...,0],x,ease(0.,22.,dz))
    add=ys(xfront(z),z)-ys(START,C(START))
    y=h[...,1]+add*ease(655.,1092.,a)**2
    y+=ease(521,879,a)*ease(1092,922,a)*(4.9*gauss(z-e,95)-4.*ease(e,e-53,z))
    y=mix(h[...,1],y,ease(0.,16.,dz))
    q=P(x,y,z)
    if np.any(abs(u)>OUT):
        q=np.where((abs(u)>OUT)[...,None],extension(abs(u),z),q)
    return q*P(1,sign(u),1)+outnorm(u)*A(off)[...,None]
def lamp(u,t,depth=0):
    # T runs down the lens. Outer end of the assembly has a swept, chiselled termination.
    a=abs(u);sweep=ease(920,1092,a)
    aa=a-89*sweep*(.79*t**.93+.21*t**3.4)
    z=line(aa)[...,2]-lampdrop(aa)*t
    return face(aa*sign(u),z,depth)
def lightpack():
    G.group=GF+'/31   Light blade'
    import finishes
    from stern import brightness
    for code,name,col,k in [
        ('diffuser','Guide   •   Opal',(.607,.66,.707),4.99),
        ('inner','Guide   •   Split',(.218,.278,.369),.359),
        ('facet','Guide   •   Milled flute',(.603,.680,.774),2.15),
        ('marker','Side marker   •   Amber',(.362,.044,.0017),2.93)]:
        m,n,p,o=finishes.pbr(code,'06   /   '+name,col,.11,.299,.45,.122)
        n.put(p,'Emission Color',finishes.rgba((1.,.152,.012) if code=='marker' else (.887,.935,1.)))
        brightness(p.inputs['Emission Strength'],'DRL',k)
        m.cycles.emission_sampling='NONE'
    def crown(t):return 1.46*sin(pi*t)
    for key,a,b in [('Central bridge',-536.,536.),('Day running module',540.,1090.)]:
        center=a<0
        gen=patch if center else paired
        skin=tube if center else tubepair
        count=263 if center else 228
        u,t=grid(L(a,b,count),L(0,1,28))
        gen(key+'   /   anodized bed',lamp(u,t,-5.5),'gap',guide=-X,thick=12.)
        gen(key+'   /   surround',lamp(u,t,-2.87+crown(t)),'trim',guide=-X,thick=2.9)
        uu=L(a,b,count)
        for f in [0.,1.]:
            skin(key+'   /   gasket',lamp(uu,f,-.38),1.74,'gap',12)
        u,t=grid(L(a+1.3,b-1.3,count),L(.022,.968,38))
        # A 1.76 mm cover, plus air to the diffuser. Its perimeter is fused
        # black PC, its edges catch the soft boxes at a grazing angle.
        dep=2.81+crown(t)
        lens=lamp(u,t,dep)
        gen(key+'   /   outer lens',lens,'optic',guide=-X,thick=1.76,bevel=.37,bs=4,weighted=False)
        for edge in (lens[:,0],lens[:,-1]):
            skin(key+'   /   fused edge',edge,1.06,'trim',12)
        # Co-moulded white diffusers backed by a receding dark reflector.
        us=L(a+6.7,b-(6.7 if center else 38.24),count)
        u,t=grid(us,L(0.,1.,22))
        if center:
            v=mix(.191,.77,t)
            gen(key+'   /   light guide',lamp(u,v,-.42+crown(v)+.571*sin(pi*t)),'diffuser',guide=-X,thick=1.47,bevel=.32,bs=3,weighted=False)
            for f in [.171,.79]:
                skin(key+'   /   flange',lamp(us,f,crown(f)-.35),.79,'facet',10)
        else:
            def shoulder(u):
                return .488-.163*fairstep(631.,1051.,u)
            def spread(u,t):
                return u-14.9*fairstep(934.,1051.,u)*t
            for index in [0,1]:
                seam=shoulder(u)
                gap=.005+.031*fairstep(614.,1037.,u)
                v=mix(.133,seam-gap,t) if not index else mix(seam+gap,.851,t)
                q=lamp(spread(u,v),v,-.35+crown(v)+.447*sin(pi*t))
                gen(key+'   /   upper guide' if not index else key+'   /   main guide',q,'diffuser',guide=-X,thick=1.52,bevel=.241,bs=4,weighted=False)
            f=shoulder(u)
            v=f+(.006+.035*fairstep(614.,1037.,u))*(2.*t-1.)
            q=lamp(spread(u,v),v,-.742+crown(v)+.31*sin(pi*t))
            gen('Blade   /   separator web',q,'inner',guide=-X,thick=.95)
            for f in [.127,.863]:
                skin(key+'   /   optic shoulder',lamp(spread(us,f),f,crown(f)-.34),.9,'facet',11)
            for j,ends in enumerate([(551.,739.),(740.,807.),(808.,1036.)]):
                u,t=grid(L(*ends,81),L(.875,.921,5))
                q=lamp(spread(u,t),t,-.47+crown(t))
                gen('Blade   /   lower screen',q,'bright' if j==1 else 'clear',guide=-X,thick=.54)
            u,t=grid(L(0.,1.,24),L(.064,.916,42))
            q=lamp(mix(1055.-14.7*t,1087.,u),t,-1.26+crown(t)+1.1*sin(pi*u))
            paired('Blade   /   outboard mask',q,'darksteel',guide=-X+Y,thick=.9)
            # The short end of the guide has a diamond-turned graphite light trap.
            a,t=grid(L(1059.,1082.,10),L(.157,.824,31))
            paths=lamp(a-10.*t,t,crown(t)+.025)
            for sg in [1,-1]:segments('Blade   /   end prism',paths*V(1,sg,1),.37,'satin',6)
            a,t=grid(L(863.,1041.,69),L(.899,.917,6))
            paths=lamp(spread(a,t),t,crown(t)+.06)
            for sg in [1,-1]:segments('Blade   /   stipple',paths*V(1,sg,1),.13,'darksteel',5)
    t=L(0.,1.,31)
    tubepair('Daylight   /   separator',lamp(538.,t,1.05+crown(t)),2.61,'trim',16)
    for off in [-3.025,3.025]:
        tubepair('Daylight   /   polished edge',lamp(538.+off,t,1.77+crown(t)),.436,'bright',10)
def ports():
    G.group=GF+'/32   Bumper cover'
    # separated lamp pocket, outboard curtain and negative lower intake
    top=[(621.,581.),(781.,602.),(944.,611.),(1007.5,615.),(1004.,552.),(957.,553.),(743.,538.),(691.,535.),(654.,553.)]
    vent=[(971.,561.),(1004.,557.),(1002.,505.),(998.,457.),(985.,333.),(978.,297.),(916.,293.),(818.,293.),(782.,299.),(752.,322.),(690.,385.),(686.,400.),(695.,410.),(756.,420.),(865.,442.),(966.,472.)]
    top_outline=corners(top,[6,22,14,6,4,14,19,20,14],8,5.3)
    vent_outline=corners(vent,[5,4,16,20,19,17,14,23,16,18,14,12,8,12,14,4],7,5.3)
    # Shared perimeter with a dark, continuous outer column
    outline=corners(top[:4]+[(1004.,552.)]+vent[2:]+[(971.,555.)]+top[6:],
        [6,22,14,6,18,22,14,17,16,17,28,18,19,18,15,10,9,21,5,4,19,19,15],7,5.3)
    u=st((0,436,55),(436,538,21),(538,652,39),(652,975,56),(975,1092,37))
    u=np.r_[u,L(OUT,OUT+148.,35)[1:]]
    u=np.r_[-u[:0:-1],u]
    u,t=grid(u,93)
    a=abs(u);w=clip((a-OUT)/148.)
    bottom=np.where(a<OUT,chin(u),cheekbase(w))
    top=np.where(a<OUT,upper(np.minimum(a,OUT)),cheek_z(w)-2.81*ease(0,.19,w))
    z=mix(bottom,top,t)
    p=np.stack((u,z),-1)
    holes=[outline,outline*V(-1,1)]
    chart('Fascia   /   main skin',p,holes,face,'qs',flip=True,clean=4.,margin=2.0,thick=2.9,bevel=.64,bs=3,weighted=False,angle=58)
    trimring('Aperture   /   return',outline,face,'qs',[(1.7,-.07),(.6,-.16),(-.6,-1.2),(-1.7,-3.3),(-2.6,-14)],guide=-X+Y)
    trimring('Aperture   /   seal',outline,face,'seal',[(-1.2,-5.),(-3.8,-3.6),(-6.,-7.8),(-8.,-25)],guide=-X+Y)
    inset('Optics   /   cavity',offset(outline,-1.2),face,'gap',-26,True,step=8,thick=1.3)
    # High / low modules have an internal cut-off optic, dark housing and a continuous smoked cover
    G.group=GF+'/33   Projectors'
    inset('Projector   /   backing',offset(top_outline,-3.),face,'trim',-24.,True,step=5.4,thick=2.)
    import finishes
    from stern import brightness
    m,n,p,o=finishes.pbr('low','06   /   Matrix emitter',(.43,.51,.58),.12,.194)
    n.put(p,'Emission Color',finishes.rgba((.847,.917,1.)))
    brightness(p.inputs['Emission Strength'],'Headlamps',168.)
    G.root['Headlamps']=0.
    G.root.id_properties_ui('Headlamps').update(default=.0)
    for j,(uc,w) in enumerate([(767.,46.),(825.,46.),(900.,54.),(954.,39.)]):
        zc=572.+(uc-760.)*.115
        u,t=grid(L(uc-w*.55,uc+w*.55,21),L(-18.,18.,17))
        z=zc+t+(u-uc)*.088
        q=face(u,z,-21.2+1.36*(1.-(t/18.)**2))
        paired('Optic well   /   '+str(j+1),q,'darksteel',guide=-X,thick=1.66,bevel=.52,weighted=False)
        u,t=grid(L(uc-w*.316,uc+w*.316,15),L(-5.82,5.82,12))
        paired('LED   /   '+str(j+1),face(u,zc+t+(u-uc)*.099,-17.6),'low',guide=-X,thick=1.15,bevel=.49)
        a,r=grid(arc(96),L(.002,1.,33))
        u=uc+powabs(cos(a),.641)*r*w*.462
        z=zc+powabs(sin(a),.77)*r*15.99+.099*(u-uc)
        q=face(u,z,-14.53+6.38*(1.-.904*r**2-.096*r**4))
        paired('Asphere   /   '+str(j+1),q,'optic',guide=-X,cu=True,thick=1.84)
        for s0,h,mat in [(.0,.91,'bright'),(-1.92,1.61,'trim')]:
            tubepair('Asphere   /   mount',face(u[:,-1],z[:,-1],-14.02+s0),h,mat,12,True,-X+Y)
        uu=L(uc-.369*w,uc+.369*w,19)
        tubepair('Shutter   /   '+str(j+1),face(uu,zc-13.65+.091*(uu-uc),-9.53),1.28,'darksteel',12)
    u,t=grid(L(940.,990.,32),L(563.,599.,31))
    paired('Projector   /   marker bezel',face(u,t,-7.41),'satin',guide=-X+Y,thick=2.01)
    u,t=grid(L(953.,964.,27),L(579.,582.,9))
    paired('Projector   /   side marker',face(u,t,-6.74),'marker',guide=-X+Y,thick=1.03,bevel=.35)
    def curved_shield(u,z,d):
        return face(u,z,d+1.93*gauss(u-833.,173.)*gauss(z-568.,30.))
    inset('Headlight   /   smoked shield',offset(top_outline,-3.3),curved_shield,'smoke',-2.93,True,step=3.,thick=2.31,bevel=.5,weighted=False)
    trimring('Headlight   /   graphic',top_outline,face,'trim',[(-1.,-7.),(-3.,-2.),(-4.23,-3.),(-7.,-7.)],guide=-X+Y)
    trimring('Headlight   /   lower edge',top_outline,face,'darksteel',[(-4.25,-3.15),(-4.75,-2.84),(-5.04,-3.24)],guide=-X+Y)
    G.group=GF+'/34   Curtain intakes'
    inset('Side intake   /   shell',offset(vent_outline,-2.6),face,'trim',-12.9,True,step=6.,thick=2.)
    trimring('Side intake   /   bezel',vent_outline,face,'trim',[(-.8,-4.),(-3.,-2.),(-6.,-7.8),(-9.,-14.1)],guide=-X+Y)
    # Concave air deflector under the body-colour spear
    u,t=grid(L(0.,1.,51),L(0.,1.,16))
    uu=mix(703.+111.*t**1.2,961.-13.*t,u)
    z=mix(401.+61.*u,302.+u*1.1,t)
    depth=-10.+7.3*ease(.32,.96,t)-5.4*sin(pi*t)+3.2*gauss(t-.21,.041)
    paired('Air deflector   /   lower',face(uu,z,depth),'trim',guide=-X+Y,thick=2.35)
    paired('Air deflector   /   knife',face(uu[:,:2],z[:,:2]-16,-5.1),'satin',guide=-X+Y,thick=4.2,bevel=1.)
    # Wrap the moulded insert up behind the lens and into the outer channel.
    u,t=grid(L(0.,1.,15),L(0.,1.,40))
    z=323.+t*229.
    x=mix(951.+17.*t,979.+21.*t,u)
    q=face(x,z,-10.1+6.76*(1.-u)**1.48+1.7*sin(pi*t))
    paired('Air curtain   /   rib',q,'trim',guide=-X+Y,thick=2.1)
    w=L(.0,1.,47)
    tubepair('Air curtain   /   edge',face(961.+6.7*w,461.+w*91.,-1.96),1.36,'satin',10)
    # Towing eye blank
    t=arc(121);uu=451.+30.2*cos(t);zz=479.+29.*sin(t)
    tube('Front   /   tow eye blank',face(uu,zz,-.28),.95,'seal',11,closed=True)
    tube('Front   /   blank chamfer',face(451.+29.*cos(t),479.+27.8*sin(t),-.28),.655,'qs',11,True)
    w=L(0.,1.,65)
    p=side(mix(START,CHEEK,w),cheek_z(w)-1.31,-1.82)
    tubepair('Cover   /   side return',p,2.17,'gap',10)
def spoiler():
    G.group=GF+'/35   Splitter & cooler'
    # Raised frame above central air opening and body-coloured bumper wings.
    u,t=grid(L(-654,654,209),L(0.,1.,13))
    outer=chin(u)
    inner=246.+116.*(1.-ease(454,598,abs(u)))
    z=mix(outer,np.minimum(outer-3.,inner),t)
    q=face(u,z,.7+3.4*np.sin(t*pi))
    patch('Intake   /   arch frame',q,'skirt',guide=-X,thick=5.,bevel=.88,weighted=False)
    u,t=grid(L(-620,620,145),L(0.,1.,10))
    h=246.+116.*(1.-ease(454,598,abs(u)))
    q=face(u,h-11*t,-t*70)
    patch('Intake   /   upper reveal',q,'trim',guide=-Z,thick=3.)
    u,t=grid(L(-650,650,138),L(0,1,13))
    q=face(u,mix(229,chin(u)+2,t),-88.)
    patch('Cooling   /   dark radiator',q,'gap',guide=-X,thick=6)
    for idx,z0 in enumerate([276,313.]):
        w=582.-idx*22
        u,t=grid(L(-w,w,97),L(0,1,6))
        q=face(u,z0-10*t,-55.-t*26.)
        patch('Cooling   /   horizontal vane %d'%(idx+1),q,'skirt',guide=Z,thick=4.2,bevel=1.1,weighted=False)
    for idx,uc in enumerate(L(-491,491,9)):
        u,t=grid(L(uc-1.8,uc+1.8,2),L(223.,357.-max(0.,abs(uc)-490)*.73,9))
        patch('Cooling   /   vertical vane %02d'%(idx+1),face(u,t,-59.),'skirt',guide=-X,thick=31.,bevel=1.13)
    # Camera at the upper edge of the intake.
    rect_solid('Bumper camera   /   mount',[92.,0.,348.],[81,61,44],'trim',9.)
    cyl('Bumper camera   /   shroud',[50.,0.,344.],-X,16,14,'skirt',42,rad=2.3)
    cyl('Bumper camera   /   jewel',[41.,0.,344.],-X,10.6,5.8,'lens',48,rad=1.4)
    cyl('Bumper camera   /   barrel',[37.9,0.,344.],-X,7.8,1.72,'blackglass',51,rad=.51)
    a,r=grid(arc(66),L(.001,1,14))
    q=P(35.8+1.17*r*r,6.87*r*cos(a),344.+6.87*r*sin(a))
    patch('Bumper camera   /   convex crystal',q,'lens',cu=True,guide=-X,thick=.48)
    tube('Bumper camera   /   bezel',P(37.1,8.87*sin(a[:,0]),344.+8.87*cos(a[:,0])),.39,'darksteel',11,True,X)
    # The leading splitter projects past the painted nose. Radius and upward sweep increase toward the corners.
    # The receiving surface and deflectors share this footprint.
    u=L(-OUT,OUT,263)[:,None]
    topz=246.+8.6*ease(459,695,abs(u))+2.4*ease(802,1092,abs(u))
    per=A([(22,9),(5.5,3.5),(-1.1,-.15),(-4.1,-3.6),(-4.6,-12.2),(-3.8,-21.5),(.9,-28.7),(14.,-38.),(51,-51.),(141,-65.)])
    q=face(u,topz)
    a=outnorm(u)
    v=q[:,0,None,:]-a*per[None,:,0,None]*mix(1.,.27,ease(630,1092,abs(u)))[...,None]+P(0,0,per[None,:,1])
    v[:,:,0]+=(0.-v[:,:,0].min())*rollx(u)
    # Follow the arch instead of leaving a vertical gap at the tip of the bumper.
    arcx=opening_x(XF,249.,-1.,444.)
    edge=v[-1]
    u0=L(0.,1.,19)[:,None]
    cx=mix(xfront(257.),arcx+2.,u0)
    h1=mix(257.,sill(arcx),u0)
    yy=ys(cx,h1)+.9
    w=ease(0.,1.,u0)
    # Thicken the black edge below the wing toward the wheel.
    rear=P(cx,yy-np.r_[9.,2.,0.,-.15,.3,1.9,4.,9.,35.,98.],h1+np.r_[7.,2.6,0.,-4.,-14.,-42.,-60.,-73.,-82.,-84.])
    corner=mix(edge[None,:,:]+X*(cx-edge[2,0])[...,None],rear,w[...,None])
    v=np.vstack((corner[:0:-1]*V(1,-1,1),v,corner[1:]))
    patch('Splitter   /   swept edge',v,'satin',guide=-X-Z*.36,thick=2.)
    u,t=grid(L(-OUT,OUT,235),L(0.,1.,15))
    topz=246.+8.6*ease(459,695,abs(u))+2.4*ease(802,1092,abs(u))
    q=face(u,topz)
    q[...,0]=mix(q[...,0]+3,578,t)
    q[...,1]*=1-t*.25
    q[...,2]-=t*49
    patch('Splitter   /   flat floor',q,'skirt',guide=Z,thick=8.)
def build():
    lightpack();ports();spoiler()
