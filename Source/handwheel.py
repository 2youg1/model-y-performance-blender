"""Sculpted lower-flat wheel, switches and hand controls. Model dimensions in mm."""
from body import *
from upholstery import stitch
from insignia import letters
from cut import offset,inset,trimring
import finishes

def build():
    import rolling
    from cabin import plane,shape,linefn
    c=V(1908.,-397.,968.)
    n=norm(X+.386*Z);b=cross(n,Y)
    h=plane(c,Y,b)
    cyl('Column   /   shroud',c-n*233,n,68.,248.,'dash',76,rad=13.)
    cyl('Column   /   gasket',c-n*134,n,70.,12.,'skirt',76,rad=3.3)
    cyl('Column   /   collar',c-n*108,n,63.,49.,'satin',76,rad=6.)
    cyl('Column   /   hub',c-n*65,n,54.,83.,'dash',76,rad=7.)
    # The stalk remains on the stationary shroud.
    a=curve([h(-52.,3.,-118.),h(-92.,-1.,-118.),h(-133.,11.,-101.),h(-183.,24.,-86.)],49)
    tube('Column   /   indicator switch',a,10.8,'dash',24)
    ax=norm(a[-1]-a[-2])
    turn('Column   /   stalk end',a[-1],ax,[(10.,-27.),(13.,-23.),(14.,-20.),(14.,15.),(13.,18.),(11.,19.8)],'skirt',48,cap=True)
    cyl('Column   /   click switch',a[-1]+ax*19.,ax,10.1,5.5,'satin',48,rad=1.9)
    for x in [-16.,14.]:cyl('Column   /   stalk witness',a[-1]+ax*x,ax,14.19,.85,'trim',48,rad=.18)
    ctrl=empty('Steering wheel   /   shaft',c,G.root,'CIRCLE',.045)
    ctrl.rotation_mode='AXIS_ANGLE';ctrl.rotation_axis_angle=(0.,*n)
    if rolling.steer in G.root:
        d=ctrl.driver_add('rotation_axis_angle',0).driver;d.type='SCRIPTED'
        v=d.variables.new();v.name='steer';v.type='SINGLE_PROP'
        v.targets[0].id=G.root;v.targets[0].data_path='["'+rolling.steer+'"]'
        d.expression='steer * 0.22689280276'  # 13:1 nominal visual coupling
    G.parent=ctrl
    finishes.pbr('nacelle','07   /   Touch key',(.007,.008,.01),.28,.254,.23,.19)
    finishes.pbr('ivory','07   /   Laser legend',(.65,.70,.747),.06,.38,emission=.124)
    def wheel(t,a,k=0):
        # A superposed thumb ledge and softened index recess. All sections
        # remain on the same periodic topology, including the bottom chord.
        s=sin(t);grip=gauss(s-.035,.279)
        w=16.66+2.67*grip+1.85*gauss(s+.571,.198)+k
        d=165.84+.56*sin(t*4.)+w*cos(a)
        d-=(17.35*gauss(s-.079,.159)+4.43*gauss(s-.445,.072))*ease(-.21,-1.,cos(a))
        x=d*cos(t)
        z=d*s+15.82*clip((-s-.758)/.242)**2
        z-=1.45*grip
        y=1.25+(w*1.147)*sin(a)-4.23*grip+1.26*gauss(s-.373,.153)
        return h(x,z,y)
    u,v=grid(arc(291),arc(48))
    patch('Handwheel   /   wrapped rim',wheel(u,v),'nappa',cu=True,cv=True,guide=lambda p:p-c)
    t=arc(437)
    tube('Handwheel   /   return seam',wheel(t,3.18,.032),.8,'seatseam',8,True,n)
    for sg in [-1.,1.]:
        stitch('Handwheel   /   inner needle line',wheel(t,3.18+sg*.168,.154),4.35,.389,'belt')
        angles=arc(64);lines=[]
        for a in [.232,-.495,-1.201]:
            u=pi*.5+sg*(pi*.5-a)
            lines.append(wheel(u,angles,.044))
        segments('Handwheel   /   grain break',lines,.342,'seatseam',7,True)
    # Each stitch crosses the inner closing seam obliquely.
    a=arc(191)
    t,x=grid(a,L(0.,1.,9))
    v=3.18+.168*(2.*x-1.)
    q=wheel(t+.023*(x-.5),v,.018+.474*sin(pi*x))
    segments('Handwheel   /   cross stitch',q,.319,'belt',7)
    # Columns supporting the switch modules. Swept lower fork with satin edges.
    p=corners([(-53.,-43.),(-42.,-99.),(-21.,-153.),(21.,-153.),(42.,-99.),(53.,-43.)],13.,9,9.)
    shape('Handwheel   /   lower joint',p,h,-33.5,43.,'dash',6.45)
    p=curve([(-48.,-54.),(-40.,-96.),(-24.,-139.),(-17.,-145.),(0.,-146.),(17.,-145.),(24.,-139.),(40.,-96.),(48.,-54.),(0.,-61.)],149,True)
    def leg(x,y,r=0):return h(x,y,11.7+r+5.6*(abs(x)/47.)**2+.035*(y+97.))
    trimring('Handwheel   /   lower spoke bezel',p,leg,'bright',[(1.,-12.),(1.19,-.8),(.92,.12),(.38,.82),(-.72,.91),(-1.14,.47),(-1.24,-4.)],n,False)
    inset('Handwheel   /   lower spoke',offset(p,-.85),leg,'bright',.026,both=False,step=4.,thick=9.35)
    p=curve([(-39.,-55.),(-30.,-89.),(-16.,-124.),(-10.,-128.),(0.,-129.),(10.,-128.),(16.,-124.),(30.,-89.),(39.,-55.),(0.,-62.)],107,True)
    trimring('Handwheel   /   lower cheek',p,leg,'satin',[(1.06,.01),(.88,.88),(.18,1.32),(-1.22,1.46),(-2.1,1.39)],n,False)
    inset('Handwheel   /   core',offset(p,-1.88),leg,'dash',1.34,both=False,step=3.,thick=1.63)
    for sg in [-1.,1.]:
        d=curve([(95.,16.,-14.,29.,19.),(114.,13.,-15.,30.,18.),(136.,14.,-13.,26.,16.),(144.,15.,-9.,29.,15.),(157.,16.,-4.,38.,12.)],29,style=1)
        t=arc(39)
        q=h(sg*d[:,0,None],d[:,1,None]+powabs(cos(t),.678)*d[:,3,None],d[:,2,None]+powabs(sin(t),.61)*d[:,4,None])
        patch('Handwheel   /   upper bridge',q,'coal',cv=True,cap=True,reverse=sg>0)
    pa=curve([(-141.,6.),(-129.,28.),(-115.,41.),(-78.,51.),(0.,56.),(78.,51.),(115.,41.),(129.,28.),(141.,6.),(132.,-3.),(77.,-13.),(0.,-21.),(-77.,-13.),(-132.,-3.)],194,True)
    shape('Handwheel   /   control carrier',pa,h,-36.5,41.7,'nacelle',5.41)
    def switches(x,y,d=0.):return h(x,y,19.74-.00104*(abs(x)-61.)**2+.044*y+d)
    for sg in [-1.,1.]:
        p=curve([(43.,-5.5),(47.,37.),(69.,49.),(102.,44.),(116.,39.),(127.,28.),(138.1,6.),(126.6,2.),(71.,-9.),(55.,-11.)],134,True)*[sg,1.]
        inset('Handwheel   /   control surface',p,switches,'nacelle',0.,flip=False,both=False,step=4.13,thick=19.,bevel=1.36)
        # Finger supports, scroll depression, and fine milled roller ridges.
        x=sg*95.6;z=17.27
        ax=norm(switches(x+.2,z)-switches(x-.2,z));d=norm(cross(ax,b))
        ctr=switches(x,z)
        cyl('Scroll   /   recess',ctr-d*.37,d,9.25,1.63,'gap',63,rad=.71)
        turn('Scroll   /   chamfer',ctr,d,[(8.64,.14),(8.79,.56),(9.,.68),(9.26,.38),(9.7,.02),(9.81,-.51)],'trim',67,True,reverse=True)
        a,t=grid(arc(128),L(-1.,1.,47))
        radii=8.25+(.062*cos(27.*pi*t+23.*a)+.062*cos(27.*pi*t-23.*a))-.55*t**6
        q=ctr-1.35*d+ax*t[...,None]*3.65+radii[...,None]*(b*cos(a)[...,None]+d*sin(a)[...,None])
        patch('Scroll   /   cross knurl',q,'satin',cu=True,cap=True)
        for ii in [-1,1]:
            cyl('Scroll   /   collar',ctr-1.361*d+ax*(3.91*ii),ax,7.79,.62,'darksteel',58,rad=.18)
            a=V(-.66,.71,-.66)
            tube('Scroll   /   arrow',switches(x+(13.+a)*ii,V(-1.68,0.,1.68)+z,.28),.177,'ivory',7)
        # Backlit symbols follow the curved touch panel.
        def icon(pts,loop=False,weight=.177,mat='ivory',y=0.):
            pts=A(pts)
            q=switches(113.7*sg+pts[:,0],z+y+pts[:,1],.231)
            tube('Control   /   legend',q,weight,mat,7,loop,n)
        icon([(-4.,0),(4.,0)],False,.668,'gap')
        icon([(-4.,.22),(4.,.22)],False,.268,'darksteel')
        a=arc(33)
        if sg>0:
            icon(np.c_[1.91*cos(a),1.91*sin(a)],True,y=9.91)
            icon([(0,.27),(1.01,-.42),(0,-1.19),(-1.06,-.42)],True,y=10.2)
            icon(corners([(-.74,-1.),(.74,-1.),(.74,1.77),(-.74,1.77)],.74,5),True,.254,y=-9.35)
            icon([(-1.55,.31),(-1.55,-.47),(-1.01,-1.49),(0.,-1.83),(1.01,-1.49),(1.55,-.47),(1.55,.31)],y=-9.35)
            icon([(0,-1.8),(0,-2.26)],y=-9.35)
            icon([(-.85,-2.34),(.85,-2.34)],y=-9.35)
        else:
            icon([(-.64,1.5),(.49,1.5),(1.56,1.22),(2.2,.37),(2.2,-.47),(1.56,-1.2),(.49,-1.5),(-.64,-1.5)],True,y=9.78)
            for j in [-1.08,-.37,.37,1.08]:icon([(-2.65,j),(-1.24,j)],y=9.78)
            icon([(-2.48,.73),(-1.4,1.44),(0.,1.64),(1.4,1.44),(2.48,.73),(1.33,-1.43),(-1.33,-1.43)],True,y=-9.61)
            icon([(-.03,-1.82),(.89,1.13)],y=-9.61)
            for j in [-.919,.0,.919]:icon([(j,2.18),(j-.22,2.55)],y=-9.61)
    a=curve([(-139.,6.),(-133.,21.),(-121.,37.),(-104.,45.),(-67.,51.),(0.,55.1),(67.,51.),(104.,45.),(121.,37.),(133.,21.),(139.,6.)],151)
    tube('Handwheel   /   alloy rim',switches(a[:,0],a[:,1],.24),1.71,'bright',14,False,n)
    # The horn and outer airbag are crowned separately, leaving a narrow moat.
    main=curve([(0.,52.),(53.,49.),(67.,44.),(71.,24.),(65.,-21.),(53.,-59.),(41.,-72.),(0.,-76.),(-41.,-72.),(-53.,-59.),(-65.,-21.),(-71.,24.),(-67.,44.),(-53.,49.)],181,True)
    pad=curve([(0.,37.6),(33.,35.8),(47.,31.),(48.,14.),(40.,-24.),(31.,-43.),(0.,-47.),(-31.,-43.),(-40.,-24.),(-48.,14.),(-47.,31.),(-33.,35.8)],169,True)
    def air(x,y,z=0.):return h(x,y,53.+z-.00112*(x*x)-.000934*(y-4.)**2)
    trimring('Wheel   /   airbag return',main,air,'dash',[(-19.,-82.),(-6.,-67.),(-.65,-38.),(.21,-22.),(0.,-12.),(-.27,-8.),(-1.4,-5.6),(-3.3,-3.),(-6.,-1.43),(-8.5,-.46),(-11.,0.)],n,False)
    inset('Wheel   /   cushion',offset(main,-10.85),air,'dash',0.,False,False,step=4.,thick=25.)
    trimring('Wheel   /   switch shadow',pad,air,'gap',[(1.94,-.27),(1.6,.059),(.18,.15),(-.52,.17),(-.97,-.71)],n,False)
    trimring('Wheel   /   rolled horn',pad,air,'dash',[(.17,-.03),(-.13,.45),(-.67,.99),(-1.49,1.38),(-2.37,1.43)],n,False)
    inset('Wheel   /   horn',offset(pad,-2.24),air,'dash',1.43,False,False,step=3.7,thick=2.7)
    letters('Steering   /   embossed',lambda x,y,d:air(x,y+16.,1.47+d),6.27,14.11,'nacelle',.536)
    a=V(-4.,-3.,-.41,2.,2.,-.41,-3.,-4.)
    tube('Wheel   /   horn mark',air(a,V(-52.,-51.4,-51.4,-50.1,-54.2,-52.7,-52.7,-52.),.37),.22,'seatseam',7,True,n)
    G.parent=G.root
