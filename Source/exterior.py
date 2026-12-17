"""Small exterior dress parts and sensor assemblies."""
from canopy import *
from cut import *
def handles():
    G.group=GE+'/71   Flush handles'
    for j,xc in enumerate([2418.,3441.]):
        key=['Front','Rear'][j]
        z0=B0(xc)-141.+j*1.1
        def plane(u,v,off=0.):
            x=xc+u;z=z0+v+u*(.059+.017*j)
            return side(x,z,off)
        out=corners([(-102,-6),(-99,3),(-93,5),(22,5),(34,9),(43,19),(51,22),(99,22),(102,18),(95,-4),(84,-13),(72,-15),(-96,-15),(-103,-12)],
                    [4,5,4,7,6,8,5,5,3,9,6,5,6,4],6,3.1)
        trimring(key+'   /   recessed radius',out,plane,'qs',[(3.,.07),(2.,.55),(.5,.91),(-1.,.23),(-1.5,-3.1)],guide=Y)
        inset(key+'   /   deep seal',out,plane,'gap',.92,True,step=3.6,thick=2.)
        lever=offset(out,-2.65)
        trimring(key+'   /   handle bevel',lever,plane,'satin',[(.0,1.25),(-.4,2.1),(-1.75,2.9),(-2.35,3.18)],guide=Y)
        inset(key+'   /   lever',offset(lever,-2.05),plane,'satin',3.11,True,step=3.3,thick=1.27)
def repeater():
    G.group=GE+'/72   Vision'
    def plane(x,z,off=0.):
        return side(x,z,off)
    outline=corners([(1200,818),(1208,827),(1369,838),(1374,835),(1371,823),(1360,809),(1260,750),(1248,749),(1237,756),(1200,801)], [9,9,11,6,7,17,8,7,6,11],6,4.)
    trimring('Side repeater   /   seating',outline,plane,'gap',[(4.,-.1),(.2,1.36),(-1.8,3.61),(-4.,3.9)],guide=Y)
    inset('Side repeater   /   rear cover',offset(outline,-1.),plane,'satin',3.16,True,step=5.,thick=4.3)
    cp=V(1260,797.)
    v,t=grid(L(0,1,len(outline)),L(.0,.998,17))
    # blown triangular lens
    uv=mix(outline[:,None,:],cp,t[...,None])
    q=side(uv[:,:,0],uv[:,:,1],3.3+21.*(1.-(1.-t)**2)**.85)
    paired('Side repeater   /   fairing',q,'trim',guide=Y,cu=True,thick=2.3)
    for s,key in [(-1,'L'),(1,'R')]:
        n=norm(V(.77,s*.63,-.061))
        p=side(1284.,799.,11.6)*V(1,s,1)
        cyl('Side camera   /   bezel '+key,p,n,17.4,10.2,'satin',52,rad=1.84)
        cyl('Side camera   /   ceramic '+key,p+5.2*n,n,13.5,4.6,'gap',53,rad=1.44)
        cyl('Side camera   /   lens '+key,p+7.3*n,n,9.5,2.5,'lens',46,rad=1.03)
        cyl('Side camera   /   pupil '+key,p+8.42*n,n,5.9,.81,'trim',35,rad=.38)
    x,v=grid(L(1212.,1368.,51),L(.0,1.,6))
    z=816.+(x-1212)*.054+v*5.3
    q=side(x,z,6.+10.3*gauss(x-1260,52))
    paired('Repeater   /   optical slit',q,'darksteel',guide=Y,thick=1.7)
def mirror():
    G.group=GE+'/73   Mirrors'
    # panel attached to the triangular corner of the front window
    x,v=grid(L(A0+3,1650,44),L(0.,1.,29));z=mix(B(x),T(x),v)
    paired('Mirror   /   sail panel',glass_pt(x,z,4.+2.*v),'trim',guide=Y,thick=17.,bevel=.75,weighted=False)
    x,t=grid(L(1470.,1648.,31),L(0.,1.,17));z=mix(B(x)+11,T(x)-7,t)
    paired('Mirror   /   cabin grille',glass_pt(x,z,-16.),'dash',guide=-Y,thick=11.,bevel=.95,weighted=False)
    # tapered stalk
    u,t=grid(L(.0,1.,36),arc(36))
    x=mix(1548.,1635.,u)+powabs(cos(t),.62)*(94.-43.*sin(pi*u*.78))
    z=1024.+28.*u-10.6*sin(pi*u)+powabs(sin(t),.75)*(24.-9.*sin(pi*u))
    y=mix(783.,944.,u)+.17*(x-1572.)
    paired('Mirror   /   swept base',P(x,y,z),'satin',cv=True,cap=True)
    for j,(yy,w,d) in enumerate([(877,7.,46.5),(878.,3.4,45.6)]):
        for sg in [-1,1]:
            cyl('Mirror   /   hinge',[1623.,sg*yy,1039.+6.2*j],Z,d,w,['seal','trim'][j],61,rad=1.64)
    # Screen perimeter in the slightly toed-in mirror tangent plane
    d=norm(X-.234*Y+.047*Z)
    across=norm(cross(Z,d));up=cross(d,across)
    centre=V(1736.,947.16,1113.)
    outline=curve([(-103,-46),(-108,-18),(-106,32),(-98,59),(-76,69),(-19,69),(42,61),(77,48),(96,23),(107,-10),(113,-34),(105,-48),(76,-57),(32,-61),(-47,-64),(-89,-62)],n=124,cyclic=True)
    def m(x,y,z):
        return centre+np.asarray(x)[...,None]*across+A(y)[...,None]*up+A(z)[...,None]*d
    shape=A([(-.4,0.),(.25,-.35),(1.38,-2.1),(1.53,-9.),(.7,-25.),(-2.2,-49.),(-7.3,-73.),(-17.,-98.),(-37.,-119.),(-64.,-131.),(-88.,-136.)])
    # Sweep from the perimeter to the aerodynamic nose
    q=[]
    for o,z0 in shape:
        scale=1+o/108
        x=outline[:,0]*scale
        z=outline[:,1]*scale+3*(1-scale)
        q.append(m(x,z,z0+x*.076+z*.08))
    q=np.stack(q,1)
    centre2=m(0.,3.,-138.)
    q=np.concatenate((q,q[:,-1:]*.50+.5*centre2,q[:,-1:]*.03+.97*centre2),axis=1)
    paired('Mirror   /   lower case',q,'satin',guide=lambda p:p-centre2,cu=True,sub=1)
    # Painted crown is a normal offset of the actual case. Keep the pill-shaped lower edge.
    idx=np.where(outline[:,1]>-21.)[0]
    f=q[idx,4:,:].copy()
    n=normals(q,True,False)[idx,4:,:]
    center=m(0.,0.,-61.)
    if dot(n,f-center).sum()<0:n=-n
    cap=f+n*3.2
    # Turn the cap edges under towards the case. Hide the extreme tip in the colour.
    cap[:,-2:,:]+=(-d*2.45)
    paired('Mirror  /  painted cap',cap,'qs',guide=-X+Z,thick=2.9,sub=1)
    tubepair('Mirror  /  perimeter seam',cap[:,0]-n[:,0]*2.13,.94,'seal',9)
    # Seal the very front of the cavity
    patch_eyes=np.stack((q[:,-1],q[:,-1]*.05+centre2*.95),axis=1)
    paired('Mirror  /  end button',patch_eyes,'satin',guide=-X,cu=True,cap=True)
    # Contoured bezel, metallic glass and a broad rubber lip
    q=[]
    for k,z0 in [(1.,-1.6),(.997,.54),(.98,2.6),(.943,2.5),(.918,1.4),(.901,-3.6),(.893,-11.),(.884,-23.),(.85,-27.)]:
        x=outline[:,0]*k;z=outline[:,1]*k+1.4*(1-k)
        q.append(m(x,z,z0+x*.076+z*.08))
    q=np.stack(q,1)
    paired('Mirror   /   rim',q,'trim',guide=X,cu=True,thick=1.3)
    for i,k0 in enumerate([.889,.858]):
        x,z=outline.T
        v=L(.002,k0,27)[None,:]
        x=x[:,None]*v;z=z[:,None]*v
        q=m(x,z,-13.+i*2.65+x*.076+z*.08-4.2*v*v)
        paired('Mirror   /   '+['rubber backing','convex reflector'][i],q,['gap','mirror'][i],guide=X,cu=True,cap=True,thick=1.35)
    for sg in [-1,1]:
        cyl('Puddle optic',[1638.,sg*971.,1054.],-Z,10.,4.5,'lens',38,rad=1.3)
def rain():
    G.group=GE+'/74   Cowl & vision'
    # Low profile aero blades with concealed arms
    for j,(s0,s1,tip,bow0) in enumerate([(-.915,.064,.047,0),(.047,.912,.091,16)]):
        u=L(0,1,73)
        s=mix(s0,s1,u)
        x=A0+8.+j*5+2*(1.-u)**2-1.26*uwave(s)+.41*bow0*(1-u)+2.5*sin(u*pi)
        p=on_lite(x,s,2.6)
        tube('Wiper   /   rubber '+str(j+1),p,2.51,'seal',10)
        q=np.stack([p-X*5,p+Z*3.5,p+X*7.+Z*5.],1)
        patch('Wiper   /   spoiler '+str(j+1),q,'satin',guide=Z-X,thick=2.25,bevel=.37)
        foot=roof(A0+3.,s0+.125,1.)
        cyl('Wiper   /   bearing',foot,Z,10.5,7.,'skirt',24,rad=2.)
        end=p[36]+Z*4.3
        path=curve([foot,foot+V(6,21,5),mix(foot,end,.43)+Z*5.,end],24)
        tube('Wiper   /   spring arm',path,3.55,'satin',10)
        rect_solid('Wiper   /   clip',end,[18,51,9.1],'skirt',3.)
    # Silkscreen with two optical openings, on the cabin face of the glass.
    u,v=grid(L(1882,2126,82),L(-1,1,63))
    wide=lambda x:86.+.326*(x-1882)
    uv=np.stack((u,v*wide(u)),-1)
    slots=[]
    for j,sg in enumerate([-1,1]):
        a=corners([(1906,-30),(1906,30),(2044,19),(2044,-19)],9.,9,3.6)
        a[:,1]+=sg*45.
        slots.append(a)
    def lens(x,y,t=0.):
        return on_lite(x,y/we(x),-5.12+t)
    chart('Vision   /   ceramic mask',uv,slots,lens,'frit',clean=1.45,margin=.58)
    # Matte interior channels, with no faces across the apertures.
    for j,a in enumerate(slots):
        t=L(0,1,15)[None,:]
        x,y=a.T
        q=lens(x[:,None],y[:,None],-17.3*t)
        patch('Vision   /   flare hood '+str(j+1),q,'gap',guide=lambda p:np.mean(p,(0,1))-p,cu=True)
    p=corners([(1880.,-87.),(1880.,87.),(2114.,170.),(2142.,126.),(2142.,-126.),(2114.,-170.)],22,13,5.)
    x,y=p.T
    u=L(0,1,25)[None,:]
    mid=V(2012.,0.)
    b=mix(p[:,None,:],mid,.19*u[...,None]**1.19)
    q=lens(b[...,0],b[...,1],-1.35-68.*(1.-(1.-u)**2)**.68)
    patch('Vision   /   wrapped shroud',q,'dash',cu=True,guide=lambda p:p-p.mean((0,1)),thick=1.7)
    cp=mix(b[:,-1:, :],mid,L(.0,.998,22)[None,:,None])
    f=lens(cp[...,0],cp[...,1],-69.35-7*np.sin(pi*.5*L(0,1,22))[None,:])
    patch('Vision   /   underside',f,'dash',guide=-Z,cu=True,thick=2.1)
    for j,sg in enumerate([-1,1]):
        p=lens(2028.,sg*45.,-21.)
        a=norm(-X+.115*Z+.012*sg*Y)
        cyl('Optical pod   /   case '+str(j),p-6.2*a,a,15.8,27.,'trim',70,rad=1.5)
        cyl('Optical pod   /   antireflection '+str(j),p+7.5*a,a,11.6,3.,'gap',64,rad=.91)
        cyl('Forward camera   /   objective '+str(j),p+9.3*a,a,9.1,1.9,'lens',64,rad=.78)
        cyl('Forward camera   /   aperture '+str(j),p+10.1*a,a,4.15,.69,'blackglass',54,rad=.26)
        # three shallow concentric grooves on each barrel
        for u in [0,1,2]:
            r=10.1+u*.72
            turn('Optical pod   /   knurl',p+9.*a,a,[(r,-.23),(r+.12,.16),(r+.37,.18),(r+.45,-.23)],'trim',64)
    # Baked-on rear-window conductors. Centreline trace, bus bars and solder pads.
    G.group=GA+'/21   Canopy'
    traces=[]
    for x0 in L(3597,4336,18):
        s,t=grid(L(-.951,.951,198),L(-.22,.22,2))
        x=x0+4.25*s*s+t
        traces.append(on_lite(x,s,-4.205))
    batch('Heated backlight   /   18 filaments',traces,'conductor',reverse=True)
    x,w=grid(L(3576.,4356.,123),L(.941,.956,8))
    paired('Heated backlight   /   bus bars',on_lite(x,w,-4.34),'conductor',guide=Z,thick=.125)
    for sg in (-1.,1.):
        q=on_lite(3851.,sg*.953,-5.62)
        rect_solid('Heated backlight   /   contact',q,[24.,14.,2.2],'darksteel',.8,rot=(0,.22,0))
def uwave(s):return 13.*s*s
def build():
    handles();repeater();mirror();rain()
