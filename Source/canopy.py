"""Upper body: station-matched daylight opening, roof rails, and glass."""
from body import *
we=glazing_section((1240, 755.16),(1452, 719.0),(1660, 683.08),(1890, 644.03),(2140, 605.88),
        (2390, 576.85),(2680, 554.92),(3020, 536.58),(3360, 519.66),(3700, 510.13),
        (4070, 517.43),(4435, 537.0),(4610, 549.3))
def roof(x,s,d=0):
    # x is the common station at the upper side window rail, s is lateral fraction.
    xc=x+bow(x); xe=x+(.3296+.1734*ease(2112,A0,x))*bow(x)
    return P(mix(xc,xe,s*s),we(x)*s,R(xc)-roofdrop(x)*s*s+d)
def rail(x,s):
    start=roof(x,1.)
    h=T(x)
    finish=side(x,h)
    a=start+(finish-start)*V(.35,.47,.0)-P(0,0,6+3*ease(1850,1432,x))
    b=finish-(finish-start)*V(.12,.117,.0)+P(0,0,.49*roll(x))
    dz=.61*roll(x)
    rt=finish+P(0,-dz*(.261+.000408*(T(x)-B0(x))),dz)
    b=mix(b,rt,A(ease(3590.,TC,x))[...,None])
    return bez([start,a,b,finish],s)
def surface_normal(x,s):
    return norm(cross(roof(x+.25,s)-roof(x-.25,s),roof(x,s+.0004)-roof(x,s-.0004)))
def on_lite(x,s,dist):
    return roof(x,s)+surface_normal(x,s)*A(dist)[...,None]
def ceramic(i,x0,x1,width,th,key):
    # Coordinates are in a developed panel chart. Ceramic ink is printed
    # on the inner face, with a staggered dot screen reducing the opacity.
    def chart(a,b,w,rad):
        points=[]
        for x,y,t,n in [(b,w,0,166),(a,w,90,205),(a,-w,180,166),(b,-w,270,205)]:
            phi=np.radians(L(t,t+90,25))
            points.append(np.stack([x+rad*(cos(phi)-np.sign(cos(phi[12]))),y+rad*(sin(phi)-np.sign(y))],-1))
        lines=[]
        for j,p in enumerate(points):
            step=[166,205,166,205][j]
            lines.extend((p,L(p[-1],points[(j+1)%4][0],step+1)[1:-1]))
        return np.concatenate(lines,0)
    outer=chart(x0+.45,x1-.45,.994*width,3.5)
    inner=chart(x0+[39.,23.,36.][i],x1-[49.,24.,58.][i],[.961,.965,.943][i]*width,[41.,26.,36.][i])
    z=mix(outer[:,None,:],inner[:,None,:],L(0,1,13)[None,:,None])
    q=on_lite(z[...,0],z[...,1]/width,-th-.098)
    patch(key+'   /   mask',q,'frit',guide=Z,cu=True)
    h=on_lite(inner[:,0],inner[:,1]/width,-th-.114)
    loop=np.concatenate([h,h[:1]],axis=0)
    l=np.r_[0.,np.cumsum(mag(np.diff(loop,axis=0)))]
    # A second curve stores the corresponding surface normals.
    nn=surface_normal(inner[:,0],inner[:,1]/width)
    curve=CubicSpline(l,loop,bc_type='periodic')
    up=CubicSpline(l,np.vstack([nn,nn[0]]),bc_type='periodic')
    nu=round(l[-1]/2.41)
    pts=[];segs=12;phi=arc(segs)[None,:,None]
    for j,r in enumerate([1.08,.91,.677,.457,.242][:4 if i else 5]):
        a=(np.arange(nu)+.5*(j%2))*l[-1]/nu
        xaxis=norm(curve(a,1));zaxis=norm(up(a));yaxis=norm(cross(zaxis,xaxis))
        c=curve(a)+yaxis*(1.264+2.14*j)
        p=c[:,None,:]+(cos(phi)*xaxis[:,None,:]+sin(phi)*yaxis[:,None,:])*r
        pts.append(p)
    pts=np.concatenate(pts)
    ob=mesh(key+'   /   graded ceramic dots',pts,np.arange(len(pts)*segs).reshape(-1,segs),'frit',smooth=False)
    ob['Dots']=len(pts)
    ob['Pitch mm']=2.41
def roof_glass():
    G.group=GA+'/21   Canopy'
    regions=[(A0+3,2135,82,'Windscreen','wind',4.9),
             (2142,3518,122,'Panoramic roof','roof',4.3),
             (3528,END-3,79,'Liftgate glass','hatch',4.1)]
    for i,(x0,x1,k,name,m,th) in enumerate(regions):
        s,x=grid(L(-.994,.994,231),L(x0,x1,k*2-1))
        q=roof(x,s)
        patch(name,q,m,guide=Z,thick=th,bevel=.66,bs=4,weighted=False)
        ceramic(i,x0,x1,float(we((x0+x1)*.5)),th,name)
    for j,xc in enumerate([A0,2138.5,3523,END]):
        s,x=grid(L(-1.,1.,123),L(xc-8,xc+8,7))
        patch('Canopy   /   Joint '+str(j+1),roof(x,s,-5.5),'seal',guide=Z,thick=5)
        seam('Canopy   /   Flush seal '+str(j+1),roof(xc,L(-1,1,123),-2.2),4.8 if j!=2 else 6.9,'seal')
    x=L(A0,END,230)
    tubepair('Roof   /   drain seal',roof(x,.998,-3.3),3.9,'seal',12)
    G.group=GS+'/13   Roof frame'
    for i,(x0,x1,key) in enumerate([(A0,3519,'Roof rail  /  A pillar'),(3523,END,'Hatch rail  /  D pillar')]):
        x,s=grid(L(x0,x1,[321,158][i]),L(.012,1.,43))
        paired(key,rail(x,s),'qs',guide=Z+Y,thick=3.2,bevel=.66,weighted=False)
    p=rail(3521.,L(0.,1.,24))
    seam('Rail   /   split',p-V(0,1,1),3.85,'gap',True)
    G.group=GI+'/66   Headliner'
    # Header, camera shroud and inner roof ring
    for x0,x1,name in [(2073,2198,'Windscreen header'),(3484,3592,'Rear header')]:
        s,x=grid(L(-1,1,67),L(x0,x1,9))
        patch(name,roof(x,s,-11),'twill',guide=Z,thick=44,bevel=5,bs=4,weighted=False)
    x,s=grid(L(A0,END,140),L(0,1,19))
    inner=rail(x,s)-P(0,30+15*sin(pi*s),18+18*(1-s))
    paired('Cant rail   /   upholstered inner',inner,'twill',guide=Y+Z,thick=31,bevel=4.6,weighted=False)
    # A / C reveal, dark border under lip
    x,s=grid(L(A0,END,166),L(.975,1.012,5))
    paired('Glazing   /   urethane',roof(x,s,-7.8),'seal',guide=Z,thick=10.)
    x,s=grid(L(A0,END,166),L(-.1,1,12))
    paired('Roof   /   painted return',rail(x,s)-P(0,5,5),'seal',guide=Z,thick=14.)
def gla(x,z,d=0):
    return glass_pt(x,z,d)
def division(pair,t):
    a,b=pair
    return mix(a,b,t)+2.7*t*(1.-t)
def trim_height(x,upper):
    if upper:
        z=T(x)+2.9
        w=21.6+6.5*ease(2240.,1450.,x)+6.*ease(3420.,TC,x)
        return z,z-w
    drop=10.20-1.02*ease(1460.,2300.,x)-1.3*ease(2810.,3670.,x)+5.3*ease(3810.,TC,x)
    z=B(x)-drop
    return z,z+20.4+10.3*ease(3548.,TC,x)
def trim_band(x,w,k):
    start,end=trim_height(x,k)
    lo=trim_height(x,False)[0];hi=trim_height(x,True)[0]
    clearance=hi-lo
    # Join at a common centre line as the triangular side glass tapers away.
    inside=mix(lo,hi,.52)
    end=mix(inside+(-1 if k else 1)*.54,end,ease(40.,65.,clearance))
    z=mix(start,end,w)
    crown=1.55+1.42*np.sin(pi*w)**.78+1.8*(1.-w)**2
    lip=.9*ease(.91,1.,w)
    d=crown-lip+.38*(1-k)+2.8*ease(2470.,A0,x)*(1.-k)*(1.-w)
    # The trim overlaps the pressed door return, which runs outward under the lip.
    p=gla(x,z,d)
    p[...,1]+=np.maximum(0.,ys(x,z)+.94-p[...,1])*ease(.72,.0,w)*(1.-k)
    return p
def windows():
    G.group=GA+'/22   Side lights'
    # The B-pillar cover is a single uninterrupted optical moulding. The belt
    # strips are separate components, divided exactly at the door shutlines.
    edges=[(1564.,1586.),(2588.,2732.),(2746.,2835.),(3547.,3604.),(3563.,3620.),(TC-31.,TC-31.)]
    pieces=[('Front drop glass','glass'),('Pillar B   /   camera cover','blackglass'),
            ('Rear drop glass','tint'),('Division   /   quarter','glossband'),('Fixed quarter glass','tint')]
    for i,(key,m) in enumerate(pieces):
        u,v=grid([151,35,125,9,79][i],81)
        x=mix(division(edges[i],v)+1.64,division(edges[i+1],v)-1.64,u)
        z=mix(B(x)-.3,T(x)-3.65,v)
        off=-1.52 if i==1 else (-1.86 if i==3 else -3.32)
        q=gla(x,z,off)
        paired(key,q,m,guide=Y,thick=4.45 if not i else 4.15,
               bevel=.47 if i<4 else .21,bs=4,weighted=False)
    for i,edge in enumerate(edges[1:-1]):
        v=L(0,1,87);x=division(edge,v);z=mix(B(x),T(x),v)
        tubepair('Side glass   /   division %02d'%i,gla(x,z,-5.41),1.93,'seal',14)
        v,u=grid(72,L(-9.6,9.6,7));x=division(edge,v)+u;z=mix(B(x),T(x),v)
        paired('Glass run   /   %02d'%i,gla(x,z,-8.92),'frit',guide=Y,thick=4)
        if i<3:
            sign_x=-1 if i in [0,2] else 1
            x=division(edge,v)+sign_x*(10.34+u*.78);z=mix(B(x),T(x),v)
            paired('Glass run   /   inboard return %02d'%i,gla(x,z,-10.75),'seal',guide=Y,thick=3.2,bevel=.35,weighted=False)
    x,t=grid(L(TC-54,TC-1.5,27),L(0,1,24))
    paired('Quarter pane   /   ceramic tip',gla(x,mix(B(x)-1,T(x)+1,t),-5.55),'frit',guide=Y,thick=3.3)
    # A satin black extrusion and the inset gasket share a rolled contact edge.
    for k in (0,1):
        cuts=[(A0,TC)] if k else [(A0,belt(doorB)[0]-1.8),(belt(doorB)[0]+1.8,belt(doorC)[0]-1.8),(belt(doorC)[0]+1.8,TC)]
        for j,(a,b) in enumerate(cuts):
            x,w=grid(L(a,b,1+int((b-a)/4.95)),L(0.,1.,19))
            if not k:
                for ix,door in enumerate([doorB,doorC]):
                    if j in [ix,ix+1]:
                        z=mix(*trim_height(x,k),w)
                        d=door(z)-belt(door)[0]
                        x=x+d*ease(93.,0.,abs(x-belt(door)[0]))
            q=trim_band(x,w,k)
            key=['waist rail   '+str(j+1),'upper reveal'][k]
            paired('DLO  /  '+key,q,'glossband',guide=Y,thick=4.38,bevel=.52,bs=4,weighted=False)
            tubepair('DLO  /  pressure bead '+key,q[:,-1]-Y*2.1,1.84,'seal',15)
            tubepair('DLO  /  outer welt '+key,q[:,0]-Y*2.31,1.58,'seal',13)
        x,w=grid(L(A0,TC,440),L(0.,1.,9))
        start,end=trim_height(x,k)
        z=mix(start,end+(1.-2.*k)*(8.47+8.7*ease(3692.,TC,x)),w)
        paired('Side light   /   inner seal '+str(k),gla(x,z,-8.34),'seal',guide=Y,thick=5.3,bevel=.6,weighted=False)
    # Camera in piano-black pillar.
    G.group=GE+'/72   Vision'
    for sg,sd in [(1,'R'),(-1,'L')]:
        x0=2717.;z0=1374.
        p=gla(x0,z0,-1.49)*V(1,sg,1)
        a=norm(V(.04,sg,.383))
        cyl('B camera   /   aperture '+sd,p,a,17.8,.67,'trim',70,rad=.28)
        cyl('B camera   /   glass '+sd,p+a*.4,a,11.4,.57,'lens',64,rad=.2)
        cyl('B camera   /   pupil '+sd,p+a*.68,a,6.2,.34,'blackglass',44,rad=.1)
        cyl('B camera   /   infrared '+sd,p+a*.792,a,3.6,.33,'lens',44,rad=.13)
    # Solid supporting pillars behind glazing
    G.group=GI+'/66   Headliner'
    for i,edge in enumerate([(2667,2784),(3644,3687)]):
        u,v=grid(L(-1.,1.,15),L(-.16,1.05,41))
        x=division(edge,v)+u*([56,46][i]+21*(1-v));z=mix(B(x),T(x),v)
        q=gla(x,z,-18)-P(0,5*u*u,0)
        paired(['B pillar  /  wrapped','C pillar  /  wrapped'][i],q,'woven',guide=Y,thick=52.,bevel=8.,bs=5,weighted=False)
    x,w=grid(L(TC-10,4392,45),L(0.,1.,23))
    z=mix(932+0*x,T(x)-4.,w)
    paired('D pillar  /  return',side(x,z,-49),'twill',guide=Y,thick=32.)
