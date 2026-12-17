"""Light tents and location illumination. World textures use linear radiance."""
from form import *
from finishes import Nodes,new,pbr,rgba
from studio import configure,light
def loft_map(name,preset=0,w=2048):
    h=w//2
    # Parametric lighting panorama of a roof silk, negative fills and high-strip reflectors.
    el=L(-90,90,h,dtype=np.float32)[:,None]
    az=L(180,-180,w,dtype=np.float32)[None,:]
    c=np.zeros((h,w,4),np.float32);c[:,:,3]=1.
    def g(t):return np.exp(-t*t)
    def bump(t,side,fade=.08):
        return .5*(1.-np.tanh((abs(t)-side)/fade))
    def add(t,col):
        c[:,:,:3]+=A(t)[...,None]*np.asarray(col,np.float32)
    def delta(a):return np.mod(az-a+180.,360.)-180.
    def panel(a,alt,width,height,hardness,energy,tint=(1,1,1),slope=0,falloff=0):
        ph=delta(a)
        e=el-alt-slope*ph
        sh=bump(ph,width*.5,hardness)*bump(e,height*.5,hardness)
        if falloff:sh*=np.clip(.5-e*falloff/height,.02,1.)
        add(sh*energy,tint)
    if preset==0:
        add(.041+.089*g(el/17.)+.046*g((el-42)/28.),(.91,.961,1.05))
        add(1.03*g((el+11)/17.),(.835,.89,.96))
        add(1.52*g((el-51)/23.)*g(delta(119)/81.),(1.,1.,1.))
        add(.87*g((el-39)/18.)*g(delta(-66)/61.),(.843,.94,1.))
        panel(-32,52,89,23,3.75,4.54,(.96,.99,1.),.09,1.)
        panel(92,34,102,11,1.12,7.74,(.969,.976,1.),-.07,.71)
        panel(149,12,37,29,2.7,2.8,(1.,.909,.797),.4,1.)
        panel(-107,22,51,9,1.25,5.12,(.86,.935,1.),.12,.82)
        panel(-163,14,21,38,5.7,2.84,(1.,.929,.84),.19,.82)
        panel(8,3,21,15,1.3,1.35,(.81,.88,.977),.24,.33)
        panel(63,6,22,3,.54,3.04,(.93,.95,1.))
        add(1.07*g((el-79)/22.),(.73,.799,.94))
    elif preset==1:
        add(.011+.055*g(el/8.),(.71,.812,1.))
        add(.31*g((el-71)/24.),(.7,.831,1.))
        add(.31*g((el-21)/13.)*g(delta(10)/32.),(1.,.805,.606))
        panel(91,19,90,10,1.55,7.56,(1.,.675,.434),.08,1)
        panel(-106,34,73,6,.93,6.81,(.545,.783,1.),.06,1.)
        panel(170,6,34,6,.65,1.42,(.69,.84,1.),-.07)
        panel(-9,21,36,8,1.36,5.79,(1.,.834,.624),-.28)
        panel(40,53,56,14,1.04,2.34,(.75,.824,1.),.09,.74)
        panel(-17,3,18,4,.56,2.1,(.72,.94,1.),-.1)
    elif preset==6:
        # Broad, overlapping softboxes with negative fill around the perimeter.
        A0=np.arange(-180.,180.,30.)
        T0=np.r_[-55.,-39.,-30.,-23.,-17.,-13.,-9.,-6.,-3.,.0,3.,6.,9.,12.,15.,18.,22.,26.,30.,35.,41.,48.,57.,67.,78.,89.]
        ss=np.r_[13.,10.,8.,6.,4.,3.,2.7,2.46,2.35,2.31,2.31,2.4,2.6,2.9,3.1,3.3,3.6,4.,4.31,5.,5.87,6.93,7.8,8.1,8.6,9.]
        power=np.load(os.environ.get('Y_STUDIO_WEIGHTS',D/'Radiance'/'studio6.npy'))
        for t,s,row in zip(T0,ss,power):
            sig=22.87+58.*ease(61.,89.,abs(t))
            curve=sum(coef*g(delta(a)/(sqrt(2.)*sig))*(23.2/sig) for a,coef in zip(A0,row))
            add(2.3*g((el-t)/(s*sqrt(2.)))*curve,(.965,.967,1.))
        add(.033,(.891,.932,1.))
    elif preset==7:
        add(.023+.061*g(el/13.),(.892,.911,.965))
        add(.71*g((el-17.)/22.)+.4*g((el-60.)/23.),(.975,.971,1.))
        add(1.2*g((el-18.)/15.)*g(delta(-58.)/49.),(1.,.986,.947))
        add(2.37*g((el-3.6)/5.1)*g(delta(-108.)/57.),(.964,.961,1.))
        add(2.83*g((el-42.)/23.)*g(delta(-143.)/26.),(.985,.973,1.))
        panel(-82.,52.,82.,32.,5.7,2.54,(.952,.965,1.),-.133,.743)
        panel(-40.,6.4,47.,12.4,3.14,2.67,(1.,.978,.949),.064,.852)
        panel(134.,12.,92.,24.,3.58,3.43,(.948,.962,1.),.072,1.)
        panel(19.,12.,54.,6.,.9,3.1,(.951,.963,1.),-.06,.811)
        add(1.51*g((el-83.)/19.),(.999,.98,.965))
        add(.43*g((el+11.)/9.4),(.922,.94,1.))
    elif preset==8:
        add(.022+.029*g(el/19.),(.921,.928,1.))
        add(.92*g((el-29.)/22.)+.91*g((el-64.)/25.),(.956,.974,1.))
        add(1.2*g((el-27.)/17.)*g(delta(-52.)/52.),(1.,.966,.956))
        add(3.5*g((el-3.)/4.7)*(.41+.5*g(delta(-120.)/50.)),(.938,.948,1.))
        add(1.85*g((el-39.)/17.)*g(delta(-132.)/37.),(1.,.969,.976))
        panel(-89.,52.,78.,31.,5.3,4.55,(.94,.95,1.),.04,.928)
        panel(-20.,21.,42.,16.,1.55,4.65,(.971,.97,.953),.09,1.)
        panel(130.,13.,62.,22.,3.26,3.16,(1.,.968,.939),.125,.84)
        panel(68.,50.,53.,11.,2.,3.,(.943,.96,1.),-.35,.843)
        add(1.7*g((el-86.)/22.),(.999,.98,.965))
        add(.18*g((el+8.)/8.3),(.971,.98,1.))
    elif preset==9:
        # Inspection tunnel. The bright lines expose changes of tangency on the paint.
        elev=el+.047*delta(-90.)*g(delta(-90.)/115.)-.052*delta(90.)*g(delta(90.)/100.)
        add(.022,(.921,.937,1.))
        add(3.15*bump((elev+7.)%15.-7.5,2.2,.44),(.957,.968,1.))
        add(1.62*bump((az+18.)%45.-22.5,1.66,.39)*g(el/59.),(.961,.969,1.))
    elif preset==3:
        add(.016+.032*g(el/9.),(.874,.89,.947))
        # Graded perimeter silk, negative fill at the camera and along the floor.
        add(.22*g((el+13.)/5.9),(.927,.951,1.))
        add(.37*g((el-23.)/21.),(.905,.929,1.))
        add(.25*g((el-75.)/19.),(.969,.963,1.))
        add(.98*g((el-33.)/30.)*g(delta(-55.)/38.),(1.,.98,.959))
        add(1.16*g((el-35.)/20.)*g(delta(121.)/78.),(.96,.95,1.))
        panel(-67,27,101,17.5,2.78,7.54,(.923,.936,1.),.114,1.)
        panel(83,24,108,12.,2.29,10.28,(1.,.96,.949),-.106,.91)
        panel(-141,29,42,19,5.,5.62,(.98,.932,.901),.131,1.)
        panel(19.,6.,23.,19.,4.64,1.92,(.944,.94,1.),.38,.78)
        panel(-1.,64,87.,26.,3.48,4.11,(.879,.904,1.),.11,1.)
        panel(167.,72.,101.,10.,2.12,4.31,(1.,1.,1.),0.,.858)
        add(2.65*g((el-89)/13.),(.99,.99,1.))
    elif preset==4:
        add(.012+.023*g(el/11.),(.917,.927,1.))
        add(.25*g((el+21)/10.),(.923,.936,1.))
        add(.19*g((el-27.)/18.),(.963,.952,1.))
        add(2.82*g((el-16.)/8.8)*(.81+.45*g(delta(105.)/77.)),(.988,.963,1.))
        panel(-90,30,134.,19.,3.69,4.86,(1.,.964,.953),.088,1.)
        panel(90,21.,113.,13.,1.35,7.84,(.975,.952,1.),-.066,1.)
        panel(171.,7.,23.,6.,1.5,3.78,(.895,.913,1.),.03,1.)
        panel(-8.,48.,50.,31.,6.,7.49,(.914,.941,1.),.63,.64)
        add(1.*g((el-90.)/14.),(1.,1.,1.))
    elif preset==5:
        add(.009+.09*g(el/16.),(.981,.965,1.))
        add(1.86*g((el-27.)/18.)*(.6+.45*g(delta(-45.)/63.)),(.94,.952,1.))
        add(1.47*g((el-48.)/29.)*g(delta(102.)/61.),(.935,.951,1.))
        add(1.52*g((el-36.)/17.)*g(delta(-152.)/48.),(1.,.957,.898))
        panel(-54.,21.,82.,8.,2.8,7.9,(1.,.965,.948),.107,1.)
        panel(87.,22.,97.,14.,3.81,11.21,(.962,.933,1.),-.084,.95)
        panel(-158.,29.,45.,22.,3.85,3.71,(.935,.942,1.),.085,.99)
        panel(154.,9.,30.,7.,1.67,1.29,(1.,.936,.869),.197,.9)
        add(1.58*g((el-89.)/17.),(.958,.941,1.))
    else:
        add(.19+.39*g((el-9.)/26.),(.88,.93,1.))
        add(1.8*g((el-62)/27.),(.94,.974,1.))
        add(2.4*g((el-26)/27.)*g(delta(-120)/39.),(1.,.875,.71))
        add(2.1*g((el-37)/29.)*g(delta(97)/69.),(.765,.891,1.))
        panel(-16,33,29,63,4.,1.62,(.798,.88,.994),.41,1.)
        panel(160,27,58,21,3.7,3.86,(1.,.93,.85),.28,1.)
        panel(24,12,40,6,1.06,1.68,(1.,.929,.877),-.12)
    im=bpy.data.images.new(name+'  /  angular silk',width=w,height=h,float_buffer=True,alpha=False)
    im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(c.ravel());im.update()
    im.file_format='OPEN_EXR';im.pack()
    return im
def illuminate(sc,image,turn=0.,power=1.):
    world=sc.world
    world.use_nodes=True;t=world.node_tree;t.nodes.clear();n=Nodes(t)
    co=n.node('TexCoord',-1010,50,'Environment coordinates')
    map=n.node('Mapping',-781,50,'Rig rotation  •  Z',213)
    map.inputs['Rotation'].default_value=(0.,0.,turn)
    n.link(co.outputs['Generated'],map.inputs[0])
    env=n.node('TexEnvironment',-477,50,'Radiance texture',257)
    env.image=image
    env.interpolation='Linear'
    n.link(map.outputs[0],env.inputs[0])
    bg=n.node('Background',-106,50,'Exposure  /  W',196)
    n.link(env.outputs[0],bg.inputs[0]);n.put(bg,1,power)
    output=n.node('OutputWorld',200,50,'World')
    n.put(output,0,bg.outputs[0])
    world.cycles.sampling_method='AUTOMATIC'
def cove(sc,tag,colour=(.175,.183,.196),horizon=(.72,.78,.86),ceiling=(.111,.137,.175),rough=.329,gloss=.125):
    # The visible floor receives all contact shadows. Further back a very large cove
    # is softly self-lit. Indirect rays see the assigned lighting panorama.
    m,n,p,output=pbr('floor'+tag,'Stage  /  '+tag+'  neutral cyclorama',colour,gloss,rough,spec=.33)
    n.t.links.remove(output.inputs[0].links[0])
    output.location=(1640,42)
    geo=n.node('NewGeometry',-1550,300,'World position')
    sep=n.node('SeparateXYZ',-1310,60,'Height')
    n.put(sep,0,geo.outputs[0])
    point=n.node('VectorMath',-1310,433,'Radius',operation='LENGTH');n.put(point,0,geo.outputs[0])
    d=point.outputs['Value']
    shade=n.node('MapRange',-820,176,'Floor blend',interpolation_type='SMOOTHSTEP')
    n.put(shade,0,d);n.put(shade,1,2.78);n.put(shade,2,8.66)
    lightblend=n.node('MapRange',-771,509,'Horizon graduation',interpolation_type='SMOOTHSTEP')
    n.put(lightblend,0,sep.outputs[2]);n.put(lightblend,1,-1.35);n.put(lightblend,2,3.48)
    cs=n.mix(lightblend.outputs[0],rgba(horizon),rgba(ceiling),-505,551,'Horizon')
    glow=n.node('Emission',-208,545,'Background paper')
    n.put(glow,0,cs)
    path=n.node('LightPath',-730,-429,'Visibility')
    tr=n.node('BsdfTransparent',277,760,'Open tent')
    scatter=n.node('TexNoise',-1207,-262,'Fine aggregate')
    n.put(scatter,0,geo.outputs['Position']);n.put(scatter,'Scale',141.);n.put(scatter,'Detail',3.)
    n.put(p,'Normal',n.bump(scatter.outputs[0],.16,.00019,-600,-116,'Floor grain'))
    surf=n.node('MixShader',623,374,'Sweep')
    n.put(surf,0,path.outputs['Is Camera Ray']);n.put(surf,1,tr.outputs[0]);n.put(surf,2,glow.outputs[0])
    top=n.node('MixShader',1171,127,'Floor and cove')
    n.put(top,0,shade.outputs[0]);n.put(top,1,p.outputs[0]);n.put(top,2,surf.outputs[0])
    n.put(output,0,top.outputs[0])
    m.cycles.emission_sampling='NONE'
    a=arc(174)[:,None]
    ang=L(0.,pi*.5,62)
    rr=np.r_[.001,1.4,3.,5.,7.+4.85*sin(ang),11.85]
    zz=np.r_[0.,0.,0.,0.,4.85*(1.-cos(ang)),28.]
    q=O+1000*P(rr*cos(a),rr*sin(a),zz)
    return patch('Studio  /  seamless sweep '+tag,q,m,guide=Z,cu=True)
def setup(sc,kind=0,angle=0,env=None,power=1.):
    configure(sc)
    G.group=bpy.data.collections.new('STAGE    /    '+sc.name[:2])
    sc.collection.children.link(G.group);G.group.color_tag='COLOR_03';G.parent=None
    if env is None:env=loft_map(sc.name,kind)
    illuminate(sc,env,angle,power)
    if kind==0:
        cove(sc,'Satin',(.20,.216,.244),(.72,.78,.87),(.128,.165,.236),.355,.10)
        sc.view_settings.exposure=.05
    if kind==1:
        cove(sc,'Slate',(.033,.038,.049),(.109,.147,.205),(.012,.015,.022),.285,.178)
        sc.view_settings.exposure=.10
    if kind==2:
        cove(sc,'Mist',(.224,.249,.27),(.92,.93,.94),(.39,.436,.505),.46,.088)
        sc.view_settings.exposure=-.11
    if kind>=3:
        cove(sc,'Silk'+str(kind),(.425,.421,.455),(.851,.848,.86),(.648,.654,.672),.483,.061)
        sc.view_settings.exposure=-.16
    return G.group
