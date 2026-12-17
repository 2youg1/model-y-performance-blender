"""Rear body, indirect LED panel, deck spoiler and diffuser."""
from canopy import *
import refinement
import insignia
U=1030.
# All sections use the same longitudinal parameter, including the return
# over the quarter. Fit C4 quintic plan curves with even/odd conditions at 0.
# Smoothing is in physical arc length, including the side at the far end.
ail_nodes=A([0.,182.,330.,440.,524.,591.,651.,708.,761.,805.,854.,907.,967.,U])
Xprofile=make_interp_spline(ail_nodes,A([0.,1.77127,6.03262,11.57718,17.91277,25.60501,
        36.53476,52.16576,72.25941,94.30084,125.53039,168.51182,228.2138,303.]),
        k=5,bc_type=([(1,0.),(3,0.)],[(1,1.269),(2,.00215)]))
Yprofile=make_interp_spline(ail_nodes,A([0.,181.50502,329.07125,438.21536,519.80945,
        583.99751,641.86182,692.4428,733.58704,764.31756,793.60784,818.269,838.54128,W(END)]),
        k=5,bc_type=([(1,1.),(2,0.)],[(1,.173),(2,-.0015)]))
# The liftgate is gently convex. One sharply defined return continues into the side curtain.
# The return in the stamped rear panel spans about 5 mm in section.
# Its tangent varies monotonically through the fold. A single parameter
# places each row on both the rear quarter high point and the tailgate.
lower_curve=spl([(160,4651),(222,4697),(311,4735),(400,4763),(496,4780),(555,4789.25),(612,4794.75),(647.4,4795.917)],bc=((1,.85),(1,.022)))
upper_curve=spl([(652.6,4795.1708),(703,4780.45),(824,4753.7),(942,4736.8),(1000,4735.3),(1073,4738.),(1120,4739.)],bc=((1,-.309),(1,.019)))
def Xz(z):
    k=clip((z-647.4)/5.2)
    shoulder=4795.917+5.2*(.022*k-.331*(k**3-.5*k**4))
    return np.where(z<647.4,lower_curve(z),np.where(z>652.6,upper_curve(z),shoulder))
def reference_fold(a):
    k=abs(a)/U
    return 645.96-4.22*ease(0.,.56,k)-1.24*k**4-2.85*ease(.82,1.,k)
def rise(a):
    w=fairstep(0.,693.,a)
    return mix(3.52498,0.78852,w)*fairstep(842.,592.,a)
def fold(a):
    return reference_fold(a)+rise(abs(a))
def stern_grid(u,t):
    # Extra rows around the rolled edge, preserving the local measurement
    # spacing where the reflection rotates fastest.
    f=fold(u)
    return np.where(t<1.,mix(split(u),f-8.,t),
          np.where(t<2.,f-8.+(t-1.)*16.,mix(f+8.,tailbase(u),t-2.)))
def gutter(z):
    return 1011.-.115*(z-347.)-64.*clip((z-537.)/98.)**2
def backN(u):
    a=abs(u)
    return norm(P(Yprofile(a,1),sign(u)*Xprofile(a,1),0.))
from functools import lru_cache
@lru_cache(maxsize=1)
def rear_join():
    # The transverse graph of the flank supplies its value, gradient and
    # curvature to the wraparound panel. Tabulate it at submillimetre spacing.
    z=L(95.,1195.,4401)
    h=.28
    y=ys(END,z);r=ys(END+h,z);l=ys(END-h,z)
    return CubicSpline(z,np.stack([y,(r-l)/(.56),(l+r-2.*y)/(h*h)],axis=-1))
def plan_x0(a,z):
    k=a/U
    ridge=z+mix(650.-reference_fold(a),18.*k**1.88,fairstep(654.,838.,z))
    return Xz(ridge)-Xprofile(a)-(Xz(ridge)-4738)*k**3
@lru_cache(maxsize=1)
def rear_tangent():
    z=L(95.,1195.,4401)
    h=.095
    p1,p2,p3=[plan_x0(U-h*k,z) for k in range(1,4)]
    x1=(11.*END-18.*p1+9.*p2-2.*p3)/(6.*h)
    x2=(2.*END-5.*p1+4.*p2-p3)/(h*h)
    y,s,k=rear_join()(z).T
    # Use the one-sided limit of the rear section at U.
    dtarget=s*x1
    ddtarget=s*x2+k*x1*x1
    dy=dtarget-Yprofile(U,1)-4.*(y-W(END))/U
    ddy=ddtarget-Yprofile(U,2)-12.*(y-W(END))/U**2
    return CubicSpline(z,np.stack([y-W(END),dy,ddy],axis=1))
def plan_y0(a,z):
    y,p,pp=np.moveaxis(rear_tangent()(z),-1,0)
    span=386.
    r=clip(1.-(U-a)/span)
    return (Yprofile(a)+(a/U)**4*y + span*r**5*(r-1.)*((6.-5.*r)*p+.5*span*(r-1.)*pp))
def turn(a,z):
    # Four matched views fix the section widths, rise of the break and
    # crown. All offsets vanish through second order at the side rail.
    wm=rise(a)
    p=(z-reference_fold(a)-wm)/260.
    v=pos(p,.01)-pos(p-1.11,.193)
    w=v*(1.-v)*4.
    h=a/U
    def envelope(i,j):
        return (h*((i+j)/i))**i*((1.-h)*((i+j)/j))**j
    shoulder=envelope(6,4)
    corner=envelope(12,3)
    atcut=envelope(5,3)*(a-683.)/144.
    heel=corner*(a-817.)/116.
    # Transverse progression of slope and crown.
    r=atcut*(-3.03922*v+(-0.37279)*w)
    t=heel*(-2.12799*v+(-3.33181)*w)
    b=envelope(4,4)*-0.43812
    x=plan_x0(a,z-wm*fairstep(931.,664.,z))+.92*r+.73*t+.93*b
    x+=shoulder*(-8.41247*v+(-0.68368)*w+(-5.343967))
    x+=fairstep(U,354.,a)*(-8.24595*v+(2.03662)*w)
    x+=corner*(-7.24479*v+(1.25544)*w+(-2.303820))
    q=pos(p+.48,.27)-.48-pos(p-1.087,.149)
    y=plan_y0(a,z)+.32*r+.70*t+.35*b
    y+=shoulder*(-13.10001*q+(-0.48789)*w+(-2.514808))
    y+=corner*(-9.01371*q+(0.16929)*w+(-3.152596))
    # One field for the whole swept panel. Surface normal constraints
    # came from a shared, stationary upright in several photographs.
    h=refinement.displacement(a,z,fold,refinement.coeff)
    n=backN(a)
    return x+n[...,0]*h,y+n[...,1]*h
def plan_x(a,z):return turn(a,z)[0]
def plan_y(a,z):return turn(a,z)[1]
def back(u,z,d=0.):
    a=abs(u)
    x,y=turn(a,z)
    q=P(x,sign(u)*y,z)
    return q+backN(u)*A(d)[...,None]
def wrapped(x,z,d=0.):
    x,z=np.broadcast_arrays(x,z)
    q=side(x,z,d)
    w=x>END
    if np.any(w):
        dd=np.broadcast_to(d,x.shape)
        q[w]=back(U+END-x[w],z[w],dd[w])
    return q
def topbar(u):
    return 1086.+(C(END)-1086.)*clip(abs(u)/U)**2.
def blade_z(u):
    a=abs(u)
    return 950.19861-7.35*ease(227.,585.,a)+1.42*ease(600.,835.,a)
def tailbase(u):
    a=abs(u)
    t=clip((a-576.)/49.)
    # The lamp rolls away from the ledge and straightens under the lens.
    g=1.-(1.-t)**2.98
    shift=mix(0.79861,8.12344,fairstep(505.,635.,a))*fairstep(945.,739.,a)
    shift+=6.61216*fairstep(585.,740.,a)*fairstep(931.,802.,a)
    shift+=14.65*fairstep(844.,1011.,a)
    return blade_z(a)-(0.79861)+shift-5.5*ease(480.,666.,a)-25.45*g-10.94*fairstep(575.,716.,a)+15.94*fairstep(747.,949.,a)+2.85*fairstep(949.,U,a)
split_s=spl([(0.,574.5),(255.,573.5),(445.,569.),(550.,564.),(655.,554.5),
         (712.,548.3),(743.,543.2),(771.,536.5),(797.,527.7),(821.,513.4),
         (866.,468.2),(892.,437.2),(924.,397.3),(942.,374.9),(960.,361.0),
         (979.,358.3),(1005.,355.65),(1016.,350.2),(1027.,331.9),(1030.,float(sill(END)))],bc=((1,0.),(1,-.01)))
def split(u):
    a=abs(u)
    offset=mix(-13.18035,-3.14816,fairstep(0.,629.,a))*fairstep(898.,713.,a)
    offset+=0.12711*fairstep(655.,803.,a)*fairstep(920.,823.,a)
    return split_s(a)+offset
# Separate sprung edges. Luggage door and flexible bumper do not have the
# same radius or setback. All offsets here are in millimetres, in the panel
# frame. A section progresses from the broad panel to its 90-degree return.
def seamX(z):
    z=z-(0.78852)
    v=(z-641.)*.00385
    lo=pos(-v,.025)
    hi=v+lo
    offset=0.52+(-15.38092)*lo+(2.98273)*hi+hi*(1.-hi)*(0.843760+(-0.960400)*(hi-.42))
    dz=z-645.
    c=670.4+.2*dz-.011*(dz+np.hypot(dz,4.))
    return offset+c-.29-1.21*gauss(z-623.,27.)-.49*ease(610.,558.,z)-3.91*fairstep(648.,860.,z)+.395*gauss(z-643.,5.5)-.175*gauss(z-611.,22.)
def seam_spec(z,outboard):
    low=fairstep(651.,622.,z)
    opening=fairstep(643.,630.,z)
    crown=gauss(z-680.,109.)
    clear=3.43+.51*ease(652.,693.,z)+.31*ease(822.,903.,z)+.558*low+.74*opening+.50*gauss(z-611.,24.)
    # The lower return has a broader metal roll and more pronounced draw.
    if outboard:
        radius=1.28+.95*low
        setback=-.24-.46*low
        height=.027+.032*low
        reach=4.03
    else:
        radius=1.32+2.94*low
        setback=.01+.19*low
        height=.059+.008*low
        reach=4.34+1.45*low
    return clear,radius,setback,height,reach

def formed_edge(z,side,kind,amt):
    # Form, rolled corner and flange share tangents. 'distance' is the
    # distance back from the curved lip, measured along the panel.
    g,R,stand,H,L0=seam_spec(z,side)
    low=fairstep(651.,622.,z)
    d=np.where(kind==0,amt,0.)
    phi=np.where(kind==1,amt,np.where(kind>1,pi/2.,0.))
    seat=stand*np.exp(-((d/22.)**2))
    roll=-H*np.exp(-((d/L0)**2))
    dd=d+R*(1.-np.sin(phi))
    h=seat+roll-R*(1.-np.cos(phi))
    # Extra radius near the tangent gradually falls away over the roll.
    # Integral of a*cos(phi) or a*sin(phi), where a=B exp(-m phi).
    m=5.8
    B=(.46 if side else 5.2+.55*low)/(1.+m*m)
    s0=np.sin(phi);c0=np.cos(phi);v=np.exp(-m*phi)
    dd+=B*(np.exp(-m*pi*.5)+v*(m*c0-s0))
    h-=B*(1.-v*(m*s0+c0))
    # Blended paint return transitions to a hidden folded hem.
    w=np.where(kind==2,amt,0.)
    dd+=.052*w*w/(w+3.)
    h-=w
    us=seamX(z)
    speed=mag(back(us+.1,z)-back(us-.1,z))*5.
    u=us+(g*.5+dd)/speed*(1. if side else -1.)
    return u,h
def lower_panel(side):
    # Nonuniform station spacing resolves the flange and smooth transition.
    # Build half the lid, mirror once, and weld the centre row by indexing.
    body=st((0.,.47,63),(.47,1.,131)) if not side else L(0.,1.,91)
    flat=st((0.,4.,26),(4.,10.,22),(10.,20.,17),(20.,59.,24))
    bend=L(0.,pi*.5,23)
    flange=st((0.,1.6,9),(1.6,5.,9),(5.,11.2 if not side else 13.1,9))
    idx=np.r_[np.full(len(body)-1,-1.),np.zeros(len(flat)),np.ones(len(bend)-1),np.full(len(flange)-1,2.)][:,None]
    vals=np.r_[body[:-1],flat[::-1],bend[1:],flange[1:]][:,None]
    t=st((0.,.84,41),(.84,1.,13),(1.,2.,53),(2.,2.09,16),(2.09,2.80,96),(2.80,3.,26))[None,:]
    a=690.+0.*t
    for _ in range(6):
        z=stern_grid(a,t)
        # Solve the station of the last row on the macro panel.
        aa,h=formed_edge(z,side,0.,59.)
        a=aa
    start=a
    from crescent import CUT
    mid=mix(CUT,start,vals) if side else vals*start
    i=np.count_nonzero(idx<0)
    a=np.broadcast_to(start,(len(vals),t.shape[1])).copy()
    a[:i]=mid[:i]
    for _ in range(6):
        z=stern_grid(a[i:],t)
        aa,h=formed_edge(z,side,idx[i:],vals[i:])
        a[i:]=aa
    z=stern_grid(a,t)
    lift=np.zeros_like(z);lift[i:]=h
    q=back(a,z,lift)
    # The very inside is a tucked, black reveal. Return a separate material
    # index for these faces, retaining one manifold grid across the turn.
    idx_f=idx.ravel();val_f=vals.ravel()
    inner=(idx_f==2)|((idx_f==1)&(val_f>(1.19 if side else 1.28)))
    mi=np.outer((inner[:-1]&inner[1:]).astype(int),np.ones(q.shape[1]-1,dtype=int))
    if side:
        from crescent import form
        extension,faces=form(q[0,:,2])
        assert np.max(abs(q[0]-extension[0]))<.001
        return np.concatenate((q[::-1],extension[1:])),np.vstack((mi[::-1],faces)).ravel()
    return twin(q),np.vstack([mi[::-1],mi]).ravel()
def startDeck(u):
    a=abs(u)
    p=roof(END,a/605.)
    r=rail(END,(a-605.)/425.)
    return np.where((a>605)[...,None],r,p)*P(1,sign(u),1)
shift=spl([(0.,.0),(.155,.294),(.295,.577),(.355,.688),(.393,.727),(.425,.732),(.512,.71),(.584,.707),(.73,.769),(.87,.894),(1.,1.)])
drop=spl([(0.,0.),(.158,.086),(.295,.146),(.361,.177),(.402,.214),(.454,.297),(.566,.505),(.739,.805),(.87,.942),(1.,1.)])
def deck(u,t):
    a=abs(u);k=ease(599,1030,a)
    q0=startDeck(u);q1=back(u,topbar(u))
    tx=mix(shift(t),t,k);tz=mix(drop(t),t,k)
    z=mix(q0[...,2],q1[...,2],tz)
    y=mix(abs(q0[...,1]),abs(q1[...,1]),(.91*t+.09*t*t))
    y+=sin(pi*t)*7.3*(1.-k)*ease(420,809,a)
    y=mix(y,ys(END,z),k**5)
    x=mix(q0[...,0],q1[...,0],tx)
    return P(x,sign(u)*y,z)
def aftdeck():
    G.group=GS+'/14   Tailgate'
    u,t=grid(L(-U,U,351),st((0.,.348,26),(.348,.524,23),(.524,1,23)))
    q=deck(u,t)
    patch('Rear  /  rolled deck',q,'qs',guide=Z+X,thick=3.3,bevel=.68,weighted=False)
    u,t=grid(L(-1,1,277),arc(62))
    # A thin airfoil with a full-radius nose. Its inboard chord sits on the rear stamping.
    c=(1.+cos(t))*.5
    w=np.maximum(0.,1.-u**8.)**.61
    root=.245+(c-.5)*(.015+.284*w)
    q=deck(u*834.,root)
    x=q[...,0]+83.7*w*c**1.9
    y=q[...,1]+3.9*w*c*u
    z=q[...,2]+1.8+w*(5.65+17.1*c**2+9.28*sin(t)+2.*c)+.82*sin(t)
    q=P(x,y,z)
    import weave
    patch('Performance   /   carbon spoiler',q,'cf',cv=True,cap=True,sub=1,uv=weave.chart(q,True))
    u,t=grid(L(-1.,1.,142),L(.0,1.,16))
    w=.99*np.maximum(0.,1.-u**8.)**.61
    q=deck(825.*u,.202+(t-.5)*(.013+.173*w))
    q[...,2]+=2.6+2.88*w
    patch('Spoiler   /   mounting gasket',q,'seal',guide=Z,thick=8.4)
    # Follow the glass seam first. Only the visible painted cut continues down the sail panel.
    x=L(TC,END,90)
    t=clip((x-TC)/(END-TC))
    z=T(x)-(T(END)-C(END))*(.04*t+.41*t*t+.55*t**4)
    seam('Liftgate   /   upper cut',side(x,z,-1.1),4.0,'gap',True)
def bodypanels():
    G.group=GS+'/14   Tailgate'
    for i in [0,1]:
        q,mi=lower_panel(i)
        items=(paired if i else patch)(['Liftgate   /   lower','Rear bumper   /   side'][i],q,['qs','gap'],matids=mi,guide=X+Y*i,thick=1.58 if i else .66,bevel=.18,angle=58,bs=4,weighted=False)
        if i:
            # The 1.28 mm shoulder curl cannot take the 1.58 mm bulk
            # thickness. Thin just this return and ease into the parent panel.
            n,m=q.shape[:2]
            for ob in items:
                group=ob.vertex_groups.new(name='Lip gauge')
                for ix in range(62):
                    group.add(list(range(ix*m,ix*m+m)),float(1.-fairstep(45.,62.,ix)),'REPLACE')
                solid=next(md for md in ob.modifiers if md.type=='SOLIDIFY')
                solid.vertex_group=group.name
                solid.invert_vertex_group=True
                solid.thickness_vertex_group=.72/1.58
                next(md for md in ob.modifiers if md.type=='BEVEL').width=.000144
    z=L(544.,923.,194);a=seamX(z)
    tubepair('Liftgate   /   bulb seal',back(a,z,-17.65),4.25,'seal',24)
    zz,rr=grid(z,L(-16.,16.,17))
    paired('Liftgate   /   recessed jamb',back(seamX(zz)+rr,zz,-20.3-.018*rr**2),'gap',guide=X,thick=1.18)
    u=L(-U,U,409)
    tube('Liftgate   /   lower seal',back(u,split(u),-3.7),4.4,'gap',11)
    # Small return along the quarter panel to the wheel arch
    t,w=grid(L(0.,1.,185),L(-9.,9.,8))
    x,z=quarterline(t,w)
    paired('Rear bumper   /   recessed joint',wrapped(x,z,-10.2),'gap',guide=Y,thick=1.56)
    x,z=quarterline(t[:,0])
    tubepair('Rear bumper   /   quarter seal',wrapped(x,z,-6.20),2.82,'seal',19)
    # Side cladding from rear wheel to bumper
    x,t=grid(L(4224,END,42),L(0,1,25))
    z=mix(sill(x),194.+51.*ease(4224.,END,x),t)
    q=side(x,sill(x),1.3-(17.+21.*ease(4240.,END,x))*t*t)
    q[...,2]=z
    q=mix(q,side(x,z,-8.*t*t),ease(4396,END,x)[...,None])
    paired('Cladding   /   departure',q,'skirt',guide=Y,thick=4)
def brightness(socket,prop,strength):
    """Simple Blender property driver, no script dependency."""
    if prop not in G.root:
        G.root[prop]=1.
        G.root.id_properties_ui(prop).update(min=0.,max=20.,soft_max=3.,precision=2,default=1.,description='Emission multiplier for the lamp circuit')
    f=socket.driver_add('default_value')
    d=f.driver;d.type='SCRIPTED';v=d.variables.new()
    v.name='power';v.type='SINGLE_PROP';v.targets[0].id=G.root;v.targets[0].data_path='["'+prop+'"]'
    d.expression=str(float(strength))+'*power'
def lighting_controls():
    for key,prop,power in [('drl','DRL',5.95),('run','Rear light',9.31),('amb','Cabin light',.292)]:
        src=next(n for n in G.mat[key].node_tree.nodes if n.type=='EMISSION')
        brightness(src.inputs[1],prop,power)
    import finishes
    for mat,prop,col,power,paint in [
        ('stop','Stop light',(1.,.0019,.00093),10.6,(.026,.0035,.006)),
        ('center','Stop light',(1.,.0042,.0016),39.,(.018,.003,.0036)),
        ('ruby','Rear light',(1.,.0023,.0017),1.03,(.115,.0006,.0014)),
        ('plate','Rear light',(.81,.916,1.),2.45,(.24,.25,.28))]:
        m,tree,p,out=finishes.pbr(mat,'06   /   '+{'stop':'Brake signature','center':'High stop strip','ruby':'Position prism','plate':'Plate illumination'}[mat],paint,.32,.213,.44,.132)
        tree.put(p,'Emission Color',finishes.rgba(col))
        brightness(p.inputs['Emission Strength'],prop,power)
    G.root['Stop light']=0.
    G.root.id_properties_ui('Stop light').update(default=0.)
def blade_material():
    # A calibrated scattering lobe supplements the light from the slit. It lives in the
    # curved reflector UVs, below the actual emitters. It never follows the camera.
    from finishes import new,rgba
    m,n,out=new('tailwash','06   /   Indirect red   •   Reflector',(.192,.044,.04),.65,.34)
    out.location=(836,146)
    base=n.node('BsdfPrincipled',-46,97,'Satin reflector',233)
    for k,v in [('Metallic',.32),('Roughness',.47),('Base Color',rgba((.09,.093,.117))),('Coat Weight',.11),('Coat Roughness',.35)]:
        n.put(base,k,v)
    uv=n.node('TexCoord',-1510,710,'Ribbon coordinates')
    sp=n.node('SeparateXYZ',-1301,659,'Arc and height')
    n.put(sp,0,uv.outputs['UV'])
    edge=n.math('SUBTRACT',sp.outputs[0],.5,-1097,1022,'Centre')
    edge=n.math('ABSOLUTE',edge,0.,-890,1022,'Both tips')
    soft=n.node('MapRange',-640,999,'Tip roll-off',interpolation_type='SMOOTHSTEP')
    for k,v in enumerate([edge,.453,.5,1.,.0]): n.put(soft,k,v)
    profile=n.ramp(sp.outputs[1],[
        (0.,(0.,0.,0.)),(.17,(.005,.0,.0)),(.34,(.036,.0001,.0)),
        (.51,(.214,.0005,.0001)),(.595,(.734,.001,.0002)),(.658,(1.59,.002,.0003)),
        (.713,(3.12,.0031,.0006)),(.76,(4.16,.0062,.0009)),(.789,(3.76,.006,.0006)),
        (.808,(.268,.0009,.0001)),(.82,(1.97,.0029,.001)),(.851,(5.82,.012,.0017)),
        (.884,(7.05,.019,.002)),(.913,(4.3,.008,.0011)),(.93,(.117,.0,.0)),(.99,(.022,.0,.0))],-1007,585,'Diffuse optical falloff','LINEAR')
    glow=n.mix(soft.outputs[0],rgba(0.),profile,-435,648,'Ribbon falloff')
    emit=n.node('Emission',-45,602,'Subsurface scatter')
    n.put(emit,0,glow);brightness(emit.inputs[1],'Rear light',1.662)
    total=n.node('AddShader',440,224,'Reflected and diffused')
    n.put(total,0,base.outputs[0]);n.put(total,1,emit.outputs[0]);n.put(out,0,total.outputs[0])
    m.cycles.emission_sampling='NONE'
def reflector_depth(u,z):
    d=(z-blade_z(u))/107.
    return -23.1-22.6*d+2.65*sin(pi*d)
def lettering():
    G.group=GR+'/41   Signatures'
    def plane(a,b,d):
        z=984.+b
        return back(a,z,reflector_depth(a,z)+.96+d)
    insignia.letters('Wordmark',plane,22.4,110.,'trim',2.09)
    # Speed badge floats above a thin elastomer pad.
    def badge(a,b,d):return back(a+546.60675,726.28273+b,d+.44)
    insignia.speed('Performance   /   badge',badge,121.38227,44.31096,'enamel')
def lamps():
    G.group=GR+'/42   Indirect LED'
    lighting_controls();blade_material()
    aperture=pch([(0.,107.25),(628.,107.25),(714.,106.1),(751.,105.2),
        (790.,103.21),(812.,99.22),(832.,92.21),(841.,85.44),(850.,73.8),
        (855.,57.1),(859.,33.),(862.,11.4),(865.,.25),(870.,-2.3),(1030.,-3.5)])
    def cutoff(u):return blade_z(u)+aperture(abs(u))
    def droop(u):return 1.+.225*(abs(u)/800.)**2.34
    # Black shroud, back plate and wraparound upper window
    u,t=grid(L(-U,U,249),L(0,1,17))
    z=mix(tailbase(u),topbar(u),t)
    patch('Lamp   /   black carrier',back(u,z,-68.),'gap',guide=X,thick=6.)
    u,t=grid(L(-866.,866.,419),L(0.,1.,89))
    z=blade_z(u)+107.*t
    q=back(u,z,reflector_depth(u,z))
    # Develop optical falloff on the reflector, including the slight droop
    # measured at its outer ends. The upper physical slit has its own shadow.
    uv=np.stack(((u+850.)/1700.,t*droop(u)),-1)
    patch('Lamp   /   silver reflection blade',q,'tailwash',guide=X+Z,thick=3.1,uv=uv)
    # Below the reflection blade a narrow return reaches the lacquered liftgate.
    u,t=grid(L(-865.,865.,393),L(0,1,27))
    z=blade_z(u)+.71+2.52*t
    q=back(u,z,-23.4+27.91*t)
    patch('Lamp   /   ledge',q,'satin',guide=Z,thick=2.96)
    u,t=grid(L(-866.,866.,448),arc(24))
    q=back(u,blade_z(u)+2.16+2.1*sin(t),4.44+1.91*cos(t))
    patch('Lamp   /   rolled polished return',q,'trim',cv=True,cap=True)
    u,t=grid(L(-865.,865.,395),L(0.,1.,9))
    q=back(u,blade_z(u)-1.94*t,4.91-.95*t)
    patch('Lamp   /   reflector lower extrusion',q,'gap',guide=X,thick=4.3)
    aa=st((0.,676.,176),(676.,824.,69),(824.,877.,72),(877.,U,48))
    u,t=grid(np.r_[-aa[:0:-1],aa],L(0.,1.,29))
    z=mix(cutoff(u),topbar(u),t)
    q=back(u,z,-3.95+3.98*sin(pi*t)+3.9*ease(724.,U,abs(u)))
    patch('Lamp   /   floating brow',q,'trim',guide=X,thick=4.9,bevel=1.02,weighted=False)
    aa=aa[aa<897.]
    u,t=grid(np.r_[-aa[:0:-1],aa],L(0.,1.,15))
    z=cutoff(u)+1.25*t
    q=back(u,z,-3.95+3.9*ease(724.,U,abs(u))-69.*t)
    patch('Lamp   /   undercut',q,'trim',guide=-Z,thick=1.55)
    # Trapped direct light. The strip points down, not out towards the lens.
    u,t=grid(L(-838,838,437),L(0.,1.,10))
    z=blade_z(u)+(99.14+.33*t)/droop(u)
    q=back(u,z,-35.68-5.71*t)
    patch('Lamp   /   concealed emitter',q,'run',guide=-Z,thick=.8)
    q=back(u,z-.86,-35.35-5.96*t)
    patch('Lamp   /   internal diffuser',q,'tail',guide=-Z,thick=.61)
    # Side stop lamps, smoked lenses, reversing prisms and recessed ruby light ribbons.
    u,t=grid(st((495.,571.,33),(571.,626.,55),(626.,992.,113)),L(0,1,35))
    z=mix(tailbase(u),blade_z(u)+.55,t)
    q=back(u,z,.72+2.04*sin(pi*t)*ease(530.,573.,u))
    paired('Lamp   /   stop housings',q,'trim',guide=X+Y,thick=2.65)
    u,t=grid(L(578.,963.,183),L(.142,.89,23))
    z=mix(tailbase(u),blade_z(u)+.61,t)
    paired('Lamp   /   smoked reverse lens',back(u,z,3.4+.94*sin(pi*t)),'darksteel',guide=X+Y,thick=1.4)
    u,t=grid(L(602.,851.,143),L(.37,.70,14))
    z=mix(tailbase(u),blade_z(u),t)
    paired('Lamp   /   reversing prism',back(u,z,5.39),'clear',guide=X+Y,thick=1.35)
    u,t=grid(st((560.,632.,52),(632.,961.,105)),L(.0,1.,29))
    z=mix(tailbase(u)+1.2,blade_z(u)-1.25,t)
    paired('Lamp   /   tinted optical glass',back(u,z,4.43+4.23*sin(pi*t)*ease(576.,613.,u)),'smoke',guide=X+Y,thick=1.49)
    for j in range(3):
        u=L(853.,938.,32)
        z=tailbase(u)+9.93+6.08*j
        tubepair('Lamp   /   stop prism '+str(j),back(u,z,6.33),1.13,'tail',10)
    # The seal and small ruby dash curve into the quarter lens.
    u,t=grid(L(883.,992.,58),L(.0,1.,28))
    z=mix(blade_z(u)-3.55,topbar(u),t)
    q=back(u,z,.49+1.18*sin(pi*t))
    paired('Lamp   /   corner bezel',q,'trim',guide=X+Y,thick=5.6)
    t=L(.0,1.,26)
    u=mix(970.,963.,t);z=mix(996.,1033.,t)
    tubepair('Lamp   /   side prism',back(u,z,4.77),2.13,'ruby',12)
    # Brake light guides. The lower straight section joins the curved light above
    # a bank of shallow prisms. The red sidelight is on its own circuit.
    uv=curve([(597.,928.),(646.,924.1),(783.,922.),(849.,921.3),(890.,921.7),(906.,928.4),
              (907.,949.),(893.,1003.),(878.,1033.),(854.,1048.7),(828.,1051.),(803.,1051.4)],135)
    u,z=uv.T
    j=L(0.,1.,len(u))
    d=5.8+2.14*ease(887.,903.,u)-3.36*ease(955.,1038.,z)
    radii=(4.42+.86*ease(871.,893.,u))*(.16+.84*ease(0.,.036,j)*ease(1.,.968,j))
    path=back(u,z,d)
    b=norm(cross(backN(u),derv(path)))
    w=arc(20)
    q=path[:,None,:]+(cos(w)[None,:,None]*b[:,None,:]+sin(w)[None,:,None]*backN(u)[:,None,:]*.296)*radii[:,None,None]
    paired('Lamp   /   stop light guide',q,'stop',cv=True,cap=True,reverse=True)
    # A continuous tilted acrylic arch covers both the brake light guide
    # and the inactive silver blades at the return. Its inboard edge is clear
    # of the illuminated aperture.
    import finishes
    finishes.glass('grey_pm','06   /   Graphite optical moulding',(.778,.807,.866),.823,.0134,1.492)
    a=curve([(870.,923.),(870.,955.),(868.,988.),(862.,1016.),(854.,1035.),
             (837.,1047.),(806.,1054.),(773.,1058.)],135)
    edge=back(*a.T,3.79)
    tubepair('Lamp   /   light trap',edge,3.1,'gap',11)
    tubepair('Lamp   /   polished edge',back(*a.T,6.7),1.54,'darksteel',11)
    u,v=grid(L(.0,1.,61),L(.0,1.,86))
    ht=mix(931.,1071.,v)
    inn=pch([(930,859.),(973,860.),(1005,855.),(1026,848.),(1035,842.),
             (1048,822.),(1061,777.),(1071,757.)])(ht)
    outer=985.-10.*v
    xx=mix(inn,outer,u)
    z=mix(tailbase(xx)+.32,topbar(xx)-1.63,v)
    q=back(xx,z,4.15+4.17*sin(pi*u)**.818+3.48*sin(pi*v))
    paired('Lamp   /   wrap glass',q,'grey_pm',guide=X+Y,thick=1.81,bevel=.45,weighted=False)
    for i0 in [q[:,-1],q[-1],q[:,0]]:
        tubepair('Lamp   /   crimp',i0,1.45,'trim',11)
    u,v=grid(L(0.,1.,20),L(0.,1.,46))
    z=921.7+139.4*v
    inn=pch([(921.,892.),(953.,897.),(986.,891.),(1028.,874.),(1054.,840.),(1062.,824.)])(z)
    q=back(inn+(19.+7.*v)*u,z,4.7+.836*sin(pi*u))
    paired('Lamp   /   interior return',q,'bright',guide=X+Y,thick=1.14)
    for ix in [0,-1]:tubepair('Lamp   /   light pipe facet',q[ix],1.79,'darksteel',11)
    for k in range(12):
        a=886.8+k*3.26
        z=L(tailbase(a)+7.,946.8+1.57*k,9)
        path=back(a-.12*(z-928.),z,5.58)
        tubepair('Lamp   /   lower filaments',path,.53,'darksteel',7)
    s,x=grid(L(-.414,.414,86),L(3591.,3657.,16))
    patch('Stop lamp   /   high mount',roof(x,s,-12.5),'frit',guide=Z,thick=24.,bevel=3.,weighted=False)
    s,x=grid(L(-.386,.386,123),L(3601.,3639.,12))
    patch('Stop lamp   /   strip',roof(x,s,-9.8),'center',guide=Z,thick=1.9)
    side_lens()
    u=L(-994.,994.,623)
    tube('Lamp   /   lower return',back(u,tailbase(u),-.8),2.4,'gap',10)
    a,v=grid(L(935.,1031.,69),L(0.,1.,15))
    q=wrapped(END+U-a,tailbase(a)-14.37+25.*v,-5.33)
    paired('Lamp   /   bumper junction',q,'gap',guide=X+Y,thick=2.41)
    # A buried return closes the last daylight path where the shoulder
    # panel curves underneath the rear side lamp.
    a,v=grid(L(.0,1.,37),L(0.,1.,18))
    t=mix(974.,1051.,a)
    p=wrapped(END+U-t,tailbase(t)-7.64+11.*a+15.*v,-2.6)
    paired('Lamp   /   backing fold',p,'seal',guide=X+Y,thick=8.64)
    u=L(-U,U,623)
    tube('Lamp   /   top seal',back(u,topbar(u),-2.3),2.94,'gap',10)
    # Downward-looking camera set into the black shroud.
    cyl('Rear camera   /   bezel',back(0.,1059.,-5.7),norm(V(.89,0,-.45)),8.2,8.4,'trim',42,rad=1.)
    cyl('Rear camera   /   coated lens',back(0.,1058.,-1.8),norm(V(.89,0,-.45)),5.15,2.6,'lens',42,rad=.85)
    lettering()
def base_h(a):
    return 212.+9.2*ease(0.,780.,abs(a))+23.8*ease(720.,U,abs(a))
def edge_h(a):
    return base_h(a)+35.7+5.*ease(742.,889.,abs(a))+73.6*ease(234.,356.,abs(a))*ease(852.,725.,abs(a))
def floor_shell(u,z,d=0.):
    a=abs(u)
    h=split(a)-z
    k=clip(a/U)
    wing=ease(628.,769.,a)
    # Shadow recess below the reflected light of the upper edge. The straight region
    # of the stamping is nearly planar and gradually wraps into the outboard ramp.
    sweep=-44.*ease(20.,31.,h)+6.5*ease(98.,114.,h)*ease(315.,196.,h)
    outs=-4.+11.*ease(1.,88.,h)-13.*ease(329.,172.,z)
    delta=mix(sweep,outs,wing)*(1.-ease(864.,U,a))
    q=back(u,z,delta+d)
    x0=4740.9-.074*(422.-z)-.000335*(z-417.)**2-Xprofile(a)*.896
    x0+=7.8*ease(224.,372.,a)*ease(474.,451.,z)
    q[...,0]=mix(q[...,0],x0+d,ease(30.,54.,h)*ease(694.,487.,a))
    # Keep the terminal section coincident with the departure moulding.
    return q-P(0,sign(u)*ease(901.,U,a)*8.*clip(h/85.)**2,0)
def diffuser():
    G.group=GR+'/43   Diffuser'
    from finishes import pbr
    pbr('reartrim','04   /   Charcoal diffuser',(.0085,.0097,.0124),.19,.354,.07,.27,spec=.355,texture=(1860,.14,.000075))
    pbr('lip','04   /   Gloss carbon black',(.011,.0125,.016),.56,.217,.44,.108,spec=.435)
    a=st((0.,189.,23),(189.,411.,41),(411.,610.,30),(610.,740.,41),(740.,906.,43),(906.,U,36))
    a=np.r_[-a[:0:-1],a]
    u,t=grid(a,st((0.,.53,23),(.53,.812,23),(.812,1.,33)))
    z=mix(edge_h(u)+.3,split(u)-3.,t)
    q=floor_shell(u,z)
    patch('Rear valance   /   broad panel',q,'reartrim',guide=X,thick=4.1,bevel=.83,weighted=False,angle=40)
    # Return from the vertical split into the shaded lower opening.
    u,t=grid(a,L(.0,1.,18));z=split(u)-2.6-(17.7-12.*ease(756.,897.,abs(u)))*t
    q=floor_shell(u,z,-.15+4.3*abs(sin(pi*t))**.88)
    patch('Rear valance   /   rolled shoulder',q,'satin',guide=X,thick=3.8,bevel=.48,weighted=False)
    # Deep outer kick panels form the descending, rounded fore-aft rib.
    u,t=grid(L(0,1,43),L(0,1,56))
    x=mix(629.+141.*t,767.+167.*t,u)
    z=mix(split(x)-2.,edge_h(x)-2.,t)
    power=sin(pi*u)**1.46*ease(0.,.26,t)*ease(1.,.85,t)
    q=floor_shell(x,z,-2.+15.*power)
    paired('Diffuser   /   outer ramp',q,'reartrim',guide=X+Y,thick=3.2,bevel=.75,bs=3,weighted=False)
    # Inner walls of the side pockets, stepped, flush in the centre.
    u,t=grid(a,L(0.,1.,23));z=mix(base_h(u),edge_h(u)+.95,t)
    du=ease(225.,352.,abs(u))*ease(872.,766.,abs(u))
    depth=(16.+18.*du)*(1.-ease(.68,1.,t))*ease(1028.,855.,abs(u))
    q=floor_shell(u,z,-depth)
    patch('Diffuser   /   inner recess',q,'reartrim',guide=X,thick=5.5)
    # A closed section. No normal offset or solidify is used to form the rolled rim.
    section=curve([(-4.,5.),(1.4,5.),(8.4,2.3),(11.,-4.),(11.7,-13.1),(10.,-17.5),(4.8,-20.1),(-13.1,-20.2),(-29.2,-18.8),(-31.,-8.),(-23.,.7)],34,True)
    us=a[abs(a)<921.]
    u,r=grid(us,section[:,0]);z=edge_h(u)+section[:,1]
    q=floor_shell(u,z,r-31.*ease(804.,920.,abs(u)))
    patch('Diffuser   /   gloss lip',q,'lip',cv=True,cap=True,reverse=True)
    u,t=grid(a,L(0,1,15));z=base_h(u)
    q=floor_shell(u,z,(-15.8-18.*ease(225.,352.,abs(u))*ease(872.,766.,abs(u)))*ease(1028.,855.,abs(u)))
    q[...,0]=mix(q[...,0],4183.,t)
    q[...,1]*=1.-.20*t
    q[...,2]=mix(q[...,2],170.+16*clip(abs(u)/U),t)
    patch('Diffuser   /   underfloor',q,'skirt',guide=-Z,thick=7)
    for j,y in enumerate([463.,605.]):
        # Two individually moulded longitudinal strakes on either side of the tunnel.
        v,t=grid(L(0.,1.,18),L(0.,1.,29))
        a=y-7.*v+9.*t
        h=mix(edge_h(a)-5.,base_h(a)-9.7-6.*sin(pi*t),v)
        q=floor_shell(a,h,-11.6-16.*v**1.7)
        q[...,0]-=t*177.
        q[...,2]-=t*25.
        paired('Diffuser   /   strake %02d'%(j+1),q,'reartrim',guide=Y,thick=10.,bevel=2.3,bs=4,weighted=False)
    # Reflectors sit in the high shadow. Rounded clear section and a fine matrix backing.
    u,t=grid(L(0.,1.,77),L(0.,1.,21))
    a=mix(451.+23.*t,668.-2.*t,u)
    ds=22.7*ease(0.,.077,u)**.52*ease(1.,.904,u)**.5+.8
    z=split(a)-64.-ds*(t-.5)
    q=floor_shell(a,z,3.1+1.63*sin(pi*t))
    paired('Bumper   /   reflector lens',q,'reflect',guide=X,thick=5.9,bevel=.38,weighted=False)
    u,t=grid(L(0.,1.,38),L(0.,1.,11))
    a=mix(633.+14.*t,692.-3.*t,u)
    z=split(a)-80.6-8.5*t
    paired('Bumper   /   corner prism',floor_shell(a,z,6.+1.73*sin(pi*t)),'darksteel',guide=X,thick=4.)
    for s in (-1.,1.):
        x=back(118.*s,538.)[0]
        p=V(x-21.,118.*s,543.8)
        e=V(.0,-.019*s,0)
        rect_solid('Plate light   /   bezel',p,V(25.,69.,5.9),'trim',2.4,e)
        rect_solid('Plate light   /   diffuser',p-3.*Z,V(17.6,61.,2.1),'plate',.91,e)
    p=corners([(-163,238),(163,238),(163,307),(-163,307)],10.,8,8.)
    tube('Tow cover   /   perimeter',floor_shell(p[:,0],p[:,1],-.39),1.12,'gap',9,True)
    p=corners([(503,351),(558,351),(558,421),(503,421)],13.,8,7.)
    tube('Rear   /   tow blank',floor_shell(p[:,0],p[:,1],-.35),1.07,'gap',9,True)
def build():
    aftdeck();bodypanels();lamps();diffuser()


def side_lens():
    # Matched to both charge-door profiles. a increases towards the wheel
    # along the exterior skin and stays continuous across the quarter join.
    from cut import trimring,inset,offset
    def loc(a,z,d=.0):return wrapped(END+U-a,z,d)
    lower=spl([(998.,935.3),(1009.,938.5),(1044.,958.2),(1090.,985.9),
                (1141.,1021.93),(1178.,1048.41),(1194.,1061.5)])
    def wing(s,t,h=.0):
        a0=mix(981.7,1194.,s);a1=mix(998.,1194.,s)
        top=np.where(a0<U,topbar(a0),C(END+U-a0))-1.75
        a=mix(a0,a1,t)-2.02*sin(pi*t)*(1.-s)
        return loc(a,mix(top,lower(a1),t),h+2.59+2.08*(1.-s)+1.81*sin(pi*s)*sin(pi*t))
    u,t=grid(L(0.,1.,115),L(0.,1.,64))
    bed=wing(u,t,-1.06)
    patch('Charge port   /   L   closed',flipy(bed),'trim',guide=-Y,thick=3.41)
    patch('Marker   /   R   return',bed,'trim',guide=Y,thick=3.41)
    for ls in [bed[:,0],bed[-1],bed[:,-1],bed[0]]:
        tubepair('Side light   /   gasket',ls,1.96,'gap',11)
    u,t=grid(L(.011,.967,97),L(.025,.965,47))
    q=wing(u,t,5.)
    paired('Marker   /   optical cover',q,'grey_pm',guide=Y,thick=1.71,bevel=.38,weighted=False)
    for line in [q[:,0],q[-1],q[:,-1],q[0]]:
        tubepair('Marker   /   fused edge',line,1.62,'trim',10)
    z=L(938.,1069.,90)
    a=mix(998.,981.7,(z-937.)/133.)-1.96*sin(pi*(z-937.)/133.)
    tubepair('Marker   /   charge seam',loc(a,z,5.69),2.11,'gap',11)
    # End reflector with diagonal, paired micro-prism ridges.
    v=corners([(1003.,1034.),(1139.,1031.),(1112.,1010.),(1091.,997.7),
               (1008.,998.9)],[3.,5.,5.,8.,3.],10,3.15)
    def face(a,z,d=.0):
        return loc(a,z,6.87-.0051*(a-1001.)+.0042*(z-1004.)+d)
    inset('Marker   /   ruby reflector',v,face,'reflect',.0,True,True,3.17,thick=1.15)
    trimring('Marker   /   ruby rim',v,face,'tail',[(1.68,-.5),(.71,.53),(-.7,.73),(-1.83,.34)],Y,True)
    ribs=[]
    for j in range(59):
        s=1009.+j*2.034
        h=1000.7+.704*np.maximum(s-1086.,0.)
        z=L(h,1032.-2.1*(s-1009.)/126.,12)
        ribs.append(face(s-.136*(z-1015.),z,.458))
    for sg in [-1,1]:
        segments('Marker   /   prism ribs',[V(1,sg,1)*p for p in ribs],.263,'ruby',7)
    # Interior injection mark beneath the cover.
    f=np.stack((L(1016.,1035.,22),L(973.,964.,22)),-1)
    tubepair('Marker   /   mould datum',face(*f.T,-.37),2.21,'gap',10)
