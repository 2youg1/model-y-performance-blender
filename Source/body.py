"""Body stations, shutlines, arch returns and lower doors."""
from form import *
XF=895.;XR=3785.; H=343.
A0=1452.; TC=4059.; END=4435.; START=532.
CHEEK=686.
GS='01   Bodywork'
GA='02   Glass & trim'
GF='03   Front fascia'
GR='04   Rear fascia'
GW='05   Running gear'
GI='06   Interior'
GE='07   Exterior details'
def sill(x):
    return 234+.0147*(x-1280)+51*ease(3670,4390,x)+34*ease(660,395,x)
C=spl([(300,791),(410,789),(565,810),(740,821),(1090,828),(1450,836),(2100,862),(2850,910),(3380,956),(3800,1004),(4240,1065),(4450,1071),(4620,1070)])
# Two distinct breaks. The lower crease passes below both handles. A softer upper
# character returns from above the mirror to the top of the charging flap.
character_z=spl([(241.,790.0),(405.,789.4),(532.,float(C(START))),(720.,820.7),
                 (877.,823.1),(1026.,815.9),(1190.,790.5),(1274.,790.8),
                 (1370.,798.7),(1530.,812.2),(1750.,827.9),(2010.,845.2),
                 (2330.,864.75),(2680.,884.75),(3020.,902.3),(3420.,919.8),
                 (3820.,934.4),(4190.,944.5),(4440.,951.7),(4690.,957.4)])
def CK(x):return character_z(x)
# The front blade runs out before the hip rises on the rear door.
ridge=spl([(275.,838.),(690.,898.),(1000.,935.),(1200.,947.8),(1480.,954.4),
           (1790.,956.9),(2230.,960.8),(2450.,964.4),(2680.,973.6),
           (2870.,987.4),(3060.,1004.3),(3270.,1023.6),(3500.,1045.0),
           (3710.,1061.2),(3940.,1071.45),(4110.,1072.),(4300.,1069.05),
           (4440.,1070.25),(4650.,1075.2)])
def J(x):
    t=x-2375.
    return 422.25+.0806*t+1.92e-5*t*t+8.e-9*t**3
# DLO and roof sections. C4 chords keep a moving strip continuous at
# the windscreen, at the centre of the arch, and down the tail.
def glazing_section(*rows):
    v=A(rows)
    return make_interp_spline(v[:,0],v[:,1],k=5)
B0=lambda x:1011.+.04325*(x-A0)+.00000781*(x-A0)**2
Y0=glazing_section((800,739.0),(1120,760.5),(1452,784.7),(1850,805.2),(2280,816.3),
        (2630,812.9),(3040,792.5),(3350,766.2),(3700,724.7),(3970,690.3),
        (4230,669.0),(4600,666.8))
def sideglass(x,z):
    h=z-B0(x)
    return Y0(x)-.261*h-.000204*h**2
R=glazing_section((810, 909.37),(1000, 1003.57),(1165, 1088.0),(1350, 1184.23),(1550, 1287.43),
        (1750, 1384.34),(1950, 1466.83),(2150, 1529.6),(2350, 1572.46),(2550, 1598.38),
        (2680, 1607.5),(2785, 1610.72),(2910, 1609.91),(3130, 1597.57),(3370, 1570.87),
        (3610, 1530.77),(3850, 1477.1),(4110, 1405.67),(4360, 1325.05),(4556, 1252.69),
        (4750, 1172.2))
bow=glazing_section((1220,-419),(1452,-287),(1690,-165.7),(1940,-78.7),(2180,-23.1),
                    (2470,-1.8),(2780,0),(3110,.75),(3420,5.57),(3660,30.8),(3950,75.),
                    (4230,114.5),(4435,121.),(4640,115.))
T=glazing_section((1190, 672.95),(1350, 893.97),(1452, 1011.0),(1550, 1107.64),(1675, 1210.59),
        (1850, 1323.05),(2010, 1401.13),(2190, 1465.32),(2390, 1509.68),(2580, 1530.58),
        (2760, 1536.65),(2960, 1531.87),(3160, 1516.42),(3370, 1488.79),(3570, 1453.1),
        (3770, 1407.38),(3980, 1342.2),(4190, 1262.75),(4435, 1162.0),(4640, 1069.22))
edge_z=glazing_section((1230, 850.8),(1452, 1064.0),(1590, 1185.3),(1760, 1314.39),(1910, 1405.18),
        (2080, 1481.62),(2240, 1529.81),(2440, 1564.33),(2670, 1580.74),(2900, 1582.55),
        (3150, 1569.52),(3410, 1538.93),(3650, 1492.35),(3890, 1429.13),(4110, 1359.85),
        (4320, 1283.16),(4435, 1235.73),(4600, 1158.15))
def roofdrop(x):return R(x+bow(x))-edge_z(x)
def roll(x):return edge_z(x)-T(x)
def B(x):
    t=clip((x-3548)/(TC-3548))
    k=t*t*(.48+.52*t)
    return B0(x)+(T(TC)-B0(TC))*k
def top(x):
    return np.where(x<A0,B0(A0)+(x-A0)*.1,np.where(x<TC,B(x),T(x)))
def glass_pt(x,z,dy=0.):return P(x,sideglass(x,z)+dy,z)
# Width envelope, measured at the side character line. The arch roll and the door
# hollow are evaluated in absolute pattern space so a moving seam does not affect the reflection.
W=spl([(180,797),(275,841),(410,884),(560,908),(770,926),(950,932),(1140,930),(1370,922),(1710,913),(2200,910),(2690,916),(3090,930),(3510,940),(3765,941),(3970,930),(4200,900),(4435,853),(4600,788)])
WS=spl([(180,815),(300,866),(410,905),(650,934),(895,943),(1180,937),(1480,919),(1890,913),(2300,915),(2750,922),(3230,940),(3650,948),(3850,949),(4150,935),(4435,900),(4550,869)])
# Width and centre of a wheel opening change gradually as the side
# stamping rolls from the rocker to the crown. Units are millimetres.
def arch_section(c):
    return (448.58,444.47,6.38,10.32,2.93) if c==XF else (447.6,452.42,-7.48,34.31,10.69)
def opening(c,z):
    r,h,b,k,j=arch_section(c)
    w=(z-H)/h
    return c+b+j*(1.-w*w),r+k*(1.-w),w
def arch_radius(x,z,c):
    mid,r,w=opening(c,z)
    return 449.*np.hypot((x-mid)/r,np.maximum(0.,w))
def opening_x(c,z,sg=1.,radius=445.):
    mid,r,w=opening(c,z)
    return mid+sg*r*np.sqrt(np.maximum(0.,(radius/449.)**2-np.maximum(0.,w)**2))
def arch_angle(c,x,r=445.):
    rx,h,b,k,j=arch_section(c)
    u=np.arccos(np.clip((x-c-b)*449./((rx+k)*r),-1.,1.))
    for _ in range(12):
        cen,w,_=opening(c,H+h*(r/449.)*sin(u))
        u=np.arccos(np.clip((x-cen)*449./(r*w),-1.,1.))
    return u
def arch(c,t,r=445.):
    z=H+(r/449.)*arch_section(c)[1]*sin(t)
    mid,w,_=opening(c,z)
    return mid+w*(r/449.)*cos(t),z
def crown_z(c,x,r=445.):
    return H+(r/449.)*arch_section(c)[1]*sin(arch_angle(c,x,r))
def pos(s,h):
    # Positive part of s convolved with a compact, C1 kernel. The derivative
    # runs from 0 to 1 with no overshoot. Both pieces are exact outside ±h.
    k=clip((s+h)/(2.*h))
    return 2.*h*k**3*(1.-.5*k)+np.maximum(s-h,0.)
def fairstep(a,b,x):
    k=clip((x-a)/(b-a))
    return k*k*k*(10.+k*(-15.+6.*k))
# A common set of sections spans both doors and both wheel shoulders.
# Rows: longitudinal station, rocker, low break, main shoulder, outer slope,
# return slope, loft tension, and high-face slope. All distances in mm.
# The angular breaks soften by finite radii, independently of sampling.
section=spl([
 ( 840,916.5,940.4,935.1,.007,-.044,.012,.075),
 (1150,919.4,936.3,933.1,.031,-.045,.008,.089),
 (1330,914.2,931.0,931.5,.085,-.047,.006,.092),
 (1450,904.1,924.1,929.8,.119,-.009,.009,.098),
 (1660,889.9,914.8,925.8,.156,.116,.014,.104),
 (1960,881.9,910.9,922.4,.148,.201,.012,.103),
 (2220,882.3,911.3,920.8,.135,.225,.010,.101),
 (2500,885.8,915.5,921.5,.121,.235,.012,.104),
 (2730,890.9,921.7,924.5,.107,.221,.014,.107),
 (2950,901.0,930.7,930.8,.090,.179,.017,.111),
 (3190,919.5,941.9,938.2,.066,.056,.018,.116),
 (3420,941.6,951.0,943.7,.039,-.023,.016,.114),
 (3610,951.7,956.4,945.7,.020,-.024,.008,.109),
 (3780,952.9,958.5,945.2,.010,-.014,.002,.098),
 (3970,945.5,949.2,938.6,.009,-.009,.000,.083),
 (4210,928.7,927.3,921.6,-.013,.013,.005,.061),
 (4435,901.0,895.8,886.4,-.031,.031,.001,.058),
 (4600,872.5,860.6,847.8,-.038,.038,.003,.061)])
def stamped(x,zbot,j,c,zbase):
    # Independent endpoint slopes control a quartic between the two breaks.
    yr,yj,yc,ml,mi,b,mc=np.moveaxis(section(x),-1,0)
    D=np.maximum(c-j,60.)
    h=np.maximum(j-zbase,30.)
    above=pos(zbot-j,3.3)
    below=zbot-j-above
    p=above/D;r=1.-p
    ylow=ml*below+(yr-yj+ml*h)*(below/h)**2
    drift=(yc-yj)/D
    loft=p*r*D*((-mi-drift)*r*r+2.*b*p*r+(mc+drift)*p*p)
    return yj+(yc-yj)*p+loft+ylow,yc
def arch_y(x,z,base):
    d=np.minimum(arch_radius(x,z,XF),arch_radius(x,z,XR))
    dz=z-H
    height=(pos(dz,23.)-pos(dz-482.,43.))/447.
    # The partial flat around the lip and the softened roll have different
    # rates of radial fall. Preserve the crown of the outer stamped arc.
    leading=956.19-.000079*(x-XF)**2-.000019*(z-697.)**2-.0038*(x-XF)
    trailing=957.41-.000080*(x-XR)**2-.000026*(z-665.)**2
    plane=mix(leading,trailing,fairstep(1588.,2910.,x))-.0346*(d-449.)
    plane+=fairstep(3020.,4070.,x)*hip(x,z)*.84
    dr=pos(d-499.-6.22*fairstep(2320.,3010.,x),5.72)
    # A longer blend toward the door avoids the familiar 'pinch' beside the arch.
    fz=fairstep(370.,878.,z)
    wide=fairstep(680.,1360.,x)*fairstep(4100.,3220.,x)
    span=(221.+88.*wide+69.*fairstep(3775.,4170.,x))*(1.-.187*fz)
    t=clip(dr/span)
    weight=(1.-t)**4*(1.+1.52*t+.78*t*t)
    return base+(plane-base)*weight
def hip(x,z):
    # Taper of the rear shoulder, also applied to the wraparound patch
    # through the value, slope and curvature at its outboard end.
    station=fairstep(3671.,4508.,x)
    above=pos(z-461.,148.)
    crown=.070*above+.040*pos(z-786.,119.)-.121*pos(z-979.,94.)
    loss=crown*station
    pillar=22.1*fairstep(TC+6.,4416.,x)
    return mix(loss,pillar,fairstep(1074.,np.maximum(1147.,B0(x)),z))
def ys(x,z):
    c=CK(x);b=B0(x)
    w=W(x)+3.98*fairstep(2550.,3430.,x)+21.8*fairstep(3755.,4480.,x)
    w+=10.9*fairstep(870.,1409.,x)*(1.-fairstep(2030.,3765.,x))
    d=b-c
    j=J(x);zmin=sill(x)
    central=fairstep(1350,1925,x)*fairstep(3420,2690,x)
    low=WS(x)-37.3+7.9*fairstep(2010,3600,x)+33.8*fairstep(1510,599,x)+30.4*fairstep(3340,4240,x)
    # Develop each turn once over the whole press panel. Taking complementary
    # smoothed distances instead of blending two clamped heights prevents a
    # local flat spot exactly on a stamped line.
    t1=pos(z-c,2.63+12.5*fairstep(3280.,3610.,x)*fairstep(4220.,3900.,x))
    zlow=z-t1
    v=np.maximum((zlow-zmin)/(c-zmin),0.)
    lowp=w+(low-w)*np.maximum(0.,1.-v)**2.56+8.3*sin(pi*v)
    dz=zlow-j
    lower=pos(dz,5.1)
    ystep=clip(lower/(c-j))
    shallow=(1.-exp(-lower/91.))*(1.-ystep**1.72)**2
    lowp+=central*(-27.6*shallow+2.35*gauss(dz+21.,47))
    lowp+=(-6.8*sin(pi*v)+4.65*sin(2*pi*v))*fairstep(2750,3790,x)
    lowp+=fairstep(993.,1710.,x)*fairstep(4010.,3275.,x)*.045*(c-zlow)*gauss(c-zlow,140.)
    sf=fairstep(903.,1234.,x)
    press,yc=stamped(x,zlow,j,c,zmin)
    lowp=mix(lowp,press,sf)
    w=mix(w,yc,sf)
    # The upper stamping meets the weatherstrip on a prescribed glass tangent.
    # Its first segment is nearly planar. A second, shorter Hermite segment
    # rolls into the shoulder. At the pillar the inclination changes progressively.
    end=Y0(x)
    end=mix(end,744.-.023*(x-TC),fairstep(TC+12.,4502.,x))
    end=mix(end,807.,fairstep(A0+35.,785.,x))
    midz=ridge(x)-.000178*pos(1030.-x,69.)**2
    height=np.maximum(30.,midz-c);midz=c+height;span=b-midz
    fall=(w-end)/d
    slope=.258+.295*(fall-.44)+.043*fairstep(1950.,1240.,x)-.067*fairstep(3110.,3630.,x)*fairstep(4350.,3950.,x)
    y1=w-slope*height
    t2=pos(z-midz,5.2+1.6*fairstep(2140,1480,x)+29.8*gauss(x-2660,428))
    t3=pos(z-b,1.85)
    v0=(t1-t2)/height
    v1=(t2-t3)/span
    yA=-height*(v0*(slope-.064)+.064*v0**2)
    m1=.87*(y1-end)/span+.171
    yB=(end-y1)*v1*v1*(3.-2.*v1)-m1*span*v1*(1.-v1)**2+.261*span*v1**2*(1.-v1)
    y=lowp+yA+yB-(.261+.000204*t3)*t3
    return arch_y(x,z,y)-hip(x,z)
def side(x,z,offset=0):
    return P(x,ys(x,z)+offset,z)
# Door pattern. Positions are actual millimetres rather than fractions of a loft.
doorA=spl([(100,1451),(226,1432),(365,1412),(575,1388),(755,1381),(897,1394),(978,1426),(1011,A0),(1100,1537)])
doorB=spl([(160,2624),(249,2602),(416,2580),(605,2582),(802,2591),(943,2619),(1085,2662),(1110,2671)])
doorC=spl([(530,3496),(742,3589),(875,3645),(996,3683),(1061,3693),(1101,3683),(1150,3640),(1210,3557)])
def solve(edge,h,ini=900):
    t=ini
    for _ in range(12):t=h(edge(t))
    return edge(t),t
def base_edge(edge):return solve(edge,sill,245)
def character(edge):return solve(edge,CK)
def belt(edge):return solve(edge,B,1060)
def zfore(x):return crown_z(XF,x)
def cheek_z(w):
    # w = 0 at the light tip and 1 at the arch
    x=mix(START,CHEEK,w)
    return C(x)-(C(CHEEK)-zfore(CHEEK))*(.052*w+.772*w*w+.176*w**3)
def zArc(x):return crown_z(XR,x)
# Split of the true plastic rear bumper. A shaped gap continues up to the
# underside of the quarter lamp. Both stampings use the same ruling curve.
TX=float(opening_x(XR,658.65))
ZC=931.36
# The X station turns the corner after END and runs by true rear station.
# END + 82 lies about 95 mm rearwards on the actual wrap.
AFTER=55.
def quarterline(t,offset=0.):
    control=A([(TX,float(zArc(TX))),(4155.,664.4),(4244.,667.1),
        (4340.,670.8),(4389.,674.5),(4411.,680.1),(4423.,687.3),
        (4434.,698.6),(4443.,717.5),(4453.,755.9),(4463.,803.1),
        (4476.,861.8),(END+AFTER,ZC)])
    u=np.r_[0.,mag(np.diff(control,axis=0)).cumsum()]
    u/=u[-1]
    s=CubicSpline(u,control,bc_type='natural')
    x,z=np.moveaxis(s(t),-1,0);tx,tz=np.moveaxis(s(t,1),-1,0)
    d=offset/np.hypot(tx,tz)
    return x-d*tz,z+d*tx
def Vside(x):return side(x,B(x))
def AProfile(x):return P(x,ys(x,C(x)),C(x))
def side_patch(name,q,**kw):
    return paired(name,q,'qs',guide=Y,**kw)
def rolling(name,q,rad=.95,thick=3.5,**kw):
    return side_patch(name,q,thick=thick,bevel=rad,weighted=False,angle=47,**kw)
def main_sides():
    G.group=GS+'/11   Doors & quarter panels'
    # Sections share a character edge. Door hems get independent thickness and rolled edges.
    front=lambda z:START+0.*A(z)
    rear=lambda z:END+0.*A(z)
    # Station at the bottom of the lamp. Fold the right boundary underneath
    # the closed charge lid before returning to the outer reveal.
    def cornerline(v):
        a,b=quarterline(1.,1.70)
        f=1.-(1.-clip(v/.56))**2.25
        return mix(a,END,f),b+4.95*f+(CK(END)-b-4.95)*pos(v-.48,.12)/.52
    i1,z1=solve(doorC,zArc,740)
    cut=arch_angle(XR,i1)
    def baseline(lo,hi,wl):
        x0=base_edge(lo)[0];x1=base_edge(hi)[0] if hi!=doorC else i1
        def flat(a,b,N):
            x=L(a,b,N);return P(x,0,sill(x))[:,[0,2]]
        def vert(c,sg):
            p=c+sg*445
            for _ in range(4):p=opening_x(c,sill(p),sg)
            z=L(sill(p),H,18)
            return np.stack((opening_x(c,z,sg),z),-1)
        def arc2(c,aa,bb,n):
            x,z=arch(c,L(aa,bb,n));return np.stack([x,z],-1)
        if wl==0:return flat(x0,x1,215)
        if wl==1:
            r=vert(XF,1)[::-1]
            parts=[arc2(XF,arch_angle(XF,CHEEK),0,175),r,flat(r[-1,0],x1,17)]
        if wl==2:
            l=vert(XR,-1);parts=[flat(x0,l[0,0],106),l,arc2(XR,pi,cut,64)]
        if wl==3:
            t=L(0.,1.,135);x,z=quarterline(t,1.70)
            endx=opening_x(XR,z[0])
            x+=(endx-x[0])*(1.-t)**12
            parts=[arc2(XR,cut,arch_angle(XR,endx),119),np.stack([x,z],-1)]
        return np.vstack([p[:-1] for p in parts]+[parts[-1][-1:]])
    def make(name,lo,hi,wl):
        # The planar pattern spans sill to belt. Fair the arch grid into the longitudinal contour.
        f=baseline(lo,hi,wl);n=len(f)
        if wl!=0:
            f=np.stack([np.interp(L(0.,1.,n*2-1),L(0.,1.,n),f[:,j]) for j in range(2)],1)
            n=len(f)
        u,v=grid(n,st((0.,.84,126 if wl else 116),(.84,.971,24),(.971,.993,11),(.993,1.,6)))
        c0,h0=character(lo);c1,h1=character(hi)
        a0,a1=(1.85 if lo not in (front,rear) else 0),(1.85 if hi not in (front,rear) else 0)
        x=f[:,0,None];z=f[:,1,None]
        xx=x+a0*(1-u)-a1*u
        # Map the arc to a more even span at the shoulder. Smooth falloffs keep the edges within the panels.
        topx=(c0+a0)+(c1-a1-c0-a0)*u
        xt=mix(xx,topx,.58 if wl==0 else .26)
        if wl==1:
            # Arc-to-lamp split, then the tangent at the back of the wheel opening.
            xt=pch([(0.,START),(.35,902.),(.71,1284.),(.81,1364.),(.91,1376.),(1.,c1-a1)])(u)
        if wl==2:xt=pch([(0.,c0+a0),(.5,3208.),(.623,3265.),(.682,3293.),(.84,3402.),(1.,c1-a1)])(u)
        if wl==3:xt=mix(topx,xx-(xx[-1]-c1)*u**3,.41)
        # Match the moving pattern at both upright seams.
        for _ in range(4):
            ht=CK(xt)
            lowline=lo(ht)+a0;highline=hi(ht)-a1
            xt+=(lowline[0]-xt[0])*(1-u)**5+(highline[-1]-xt[-1])*u**5
        ht=CK(xt)
        vv=v+.068*v*(1-v)*(v-.2)
        zz=mix(z,ht,vv)
        tx=mix(xx,xt,vv)
        if wl==1:
            # Preserve the side of the side cut along the lamp tuck.
            fz=cheek_z(1.-vv[0])
            zz+=(fz-zz[0])*(1-u)**6
            tx+=(hi(zz[-1])-a1-tx[-1])*u**6
        elif wl==3:
            ex,ez=cornerline(vv[-1])
            tx+=(lo(zz[0])+a0-tx[0])*(1.-u)**6+(ex-tx[-1])*u**5
            zz+=(ez-zz[-1])*u**5
        else:tx+=(lo(zz[0])+a0-tx[0])*(1-u)**6+(hi(zz[-1])-a1-tx[-1])*u**6
        # A tipped glass boundary at the front fender and on the rear hip is lofted separately.
        if wl==3:
            from stern import wrapped
            lower=wrapped(tx,zz)
        else:
            lower=side(tx,zz)
        if wl==1:
            # The wing is one stamping from arch to bonnet. Keep a shared
            # row across the body line instead of adding a false shutline.
            from deck import fender
            end=character(doorA)[0]
            tline=(lower[:,-1,0]-START)/(end-START)
            p,r=grid(n,st((0.,.047,13),(.047,1.,133)))
            t=mix(tline[:,None],p*tline[-1],.43*fairstep(.022,.946,r))
            upper=fender(t,1.-.9949*r)
            assert np.amax(mag(upper[:,0]-lower[:,-1]))<.01
            q=np.concatenate((lower,upper[:,1:]),axis=1)
            rolling(name+'  /  single stamping',q,rad=.54)
            return lower[:,-1,:]
        u,v=grid(n,st((0.,.046,13),(.046,1.,115)))
        xt=xt[:,0:1]
        hfunc=B if wl!=3 else lambda x:np.where(x>TC,T(x),B(x))
        bx0,bh0=(A0,B(A0)) if lo==doorA else solve(lo,hfunc,1080)
        bx1,bh1=solve(hi,hfunc,1130)
        bx=mix(bx0+a0,bx1-a1,u)
        # maintain monotone spacing across the rear haunch
        if wl==3: bx=bx+.38*(xt-mix(xt[0],xt[-1],u))
        tz=mix(CK(xt),hfunc(bx),v);tx=mix(xt,bx,v)
        tx+=(lo(tz[0])+a0-tx[0])*(1-u)**4+(hi(tz[-1])-a1-tx[-1])*u**4
        tz+=v**3*(hfunc(tx[:,-1:])-tz[:,-1:])
        upper=side(tx,tz)
        q=np.concatenate((lower,upper[:,1:,:]),axis=1)
        rolling(name,q)
        return q
    f=make('Fender   /   front',front,doorA,1)
    d1=make('Door   /   front',doorA,doorB,0)
    d2=make('Door   /   rear',doorB,doorC,2)
    qr=make('Quarter   /   rear',doorC,rear,3)
    for i,e in enumerate([doorA,doorB,doorC]):
        z=L((sill(base_edge(e)[0]) if e!=doorC else z1),belt(e)[1],112)
        x=e(z)
        G.group=GA+'/26   Shutlines'
        paired('Door jamb   /   '+str(i+1),side(x[:,None]+L(-11,11,4),z[:,None],-5.8),'gap',guide=Y,thick=1.5)
    return f,d1,d2,qr
def wheelarches():
    G.group=GA+'/25   Arch extensions'
    for idx,c in enumerate([XF,XR]):
        suffix=['Front','Rear'][idx]
        def coords(r,z0=177):
            r=A(r).reshape(1,-1)
            t=L(pi,0,255)[:,None];x,z=arch(c,t,r)
            z1=mix(z0+37*(1.-idx)*ease(230,168,z0),H,L(0,1,19)[:,None])+r*0.
            z2=mix(H,z0+29*idx*ease(230,168,z0),L(0,1,19)[:,None])+r*0.
            x1=opening_x(c,z1,-1.,r)
            x2=opening_x(c,z2,1.,r)
            return np.vstack((x1[:-1],x,x2[1:])),np.vstack((z1[:-1],z,z2[1:]))
        profile=[(451,-12),(449,0),(448,1.1),(447,2.3),(444,2.9),(428,2.8),(419,2.4),(412,1.3),(408,.1),(405,-2),(404,-5),(403,-12),(403,-37),(405,-41),(410,-42)]
        pr=A(profile)
        x,z=coords(pr[:,0],168)
        y=ys(x,z)+pr[None,:,1]
        # At the opening, lips wrap the outradius without exceeding the width datum.
        y=np.minimum(y,960.)
        paired(suffix+'   /   Arch lip',P(x,y,z),'skirt',guide=Y,thick=2.1)
        x,z=coords([449],222)
        tubepair(suffix+'   /   Lip seal',side(x[:,0],z[:,0],.28),1.53,'seal')
        x,z=coords([409,410,412,416,420,420,419,415,414,411,409,400,385,355,295,215,120,30],155)
        y=A([928,908,898,883,866,827,790,755,714,675,654,632,621,616,613,610,609,608])
        paired(suffix+'   /   Formed liners',P(x,y,z),'liner',guide=lambda q:V(c,0,H)-q,thick=1.4)
        for s,key in [(-1,'L'),(1,'R')]:
            for j,t in enumerate([.24,.61,1.16,1.91,2.54,2.97]):
                dx=cos(t);dz=sin(t);x0,z0=arch(c,t,406.)
                cyl(suffix+' '+key+'   /   Liner stud %02d'%(j+1),[x0,s*886,z0],[dx,0,dz],7,4,'seal',20,rad=.7)
    # Composite flaps close the low corner of each cover to the formed liner.
    for c,s,label in [(XF,-1,'Front'),(XR,1,'Rear')]:
        h0=195. if c==XF else 189.
        u,v=grid(L(0.,1.,21),L(0.,1.,10))
        x=mix(c+s*396.,c+s*487.,v)
        z=mix(h0+8.7*sin(u*pi)-13.*(1.-u),h0+11.,v)
        y=mix(658.,893.+21.*(1.-v),u)
        q=P(x,y,z)
        paired(label+'  /  arch stop plate',q,'liner',guide=-Z,thick=17.2,bevel=2.,weighted=False)
    G.group=GA+'/24   Rockers'
    u,v=grid(139,1)
    x=mix(opening_x(XF,236.,1.,438.),opening_x(XR,268.,-1.,438.),u)
    profile=A([(14,-13),(2,-5),(-1.4,0),(-4,1.1),(-9,1),(-43,-4),(-75,-11),(-84,-20),(-86,-40),(-86,-91),(-81,-123)])
    h=sill(x);y=ys(x,h)
    q=P(x,y+profile[None,:,1],h+profile[None,:,0])
    paired('Sill   /   molded cover',q,'skirt',guide=Y,thick=3.)
    path=side(x[:,0],h[:,0],-1.8)
    tubepair('Sill   /   rocker seal',path,2.75,'seal')
    G.group=GW+'/55   Undertray'
    rect_solid('Floor   /   composite shield',[2350,0,191],[2020,1580,79],'skirt',16)
    rect_solid('Centre   /   structural pack',[2365,0,219],[3710,1220,111],'liner',21)
