"""Cabin furniture. Left hand drive, five seats, light grey trim."""
from body import *
import upholstery,insignia,weave
from upholstery import rounded,stitch
from cut import offset
def plane(c,across=Y,up=Z):
    n=norm(cross(across,up));a=norm(across);b=cross(n,a)
    def fn(x,y,z=0.):
        return A(c)+a*A(x)[...,None]+b*A(y)[...,None]+n*A(z)[...,None]
    return fn
def shape(name,p,fn,z,d,m,bevel=0):
    v=fn(p[:,0],p[:,1],z);delta=fn(0,0,d)-fn(0,0,0)
    return extrusion(name,v,delta,m,bevel=bevel,bs=4)
def linefn(name,p,fn,z,r,m,loop=True):
    return tube(name,fn(p[:,0],p[:,1],z),r,m,8,loop)
def steering():
    G.group=GI+'/63   Driver controls'
    import handwheel
    handwheel.build()
    for i,(yc,w,h) in enumerate([(-393.,92.,69.),(-251.,47.,110.)]):
        f=plane([1447.+36*i,yc,425.+14.*i],Y,Z-X*.37)
        p=corners([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],10.,6)
        shape('Pedal   /   carrier',offset(p,2.13),f,-22.,19.,'seal',2.27)
        shape(['Brake pedal','Accelerator'][i],p,f,-7.,7.,'bright',1.77)
        linefn('Pedal   /   rim',offset(p,-1.4),f,-.14,.625,'chrome')
        for j in L(-w/2+10,w/2-10,[6,3][i]):
            tube('Pedal   /   rubber insert',f(j,L(-h*.38,h*.38,6),.35),3.02,'seal',12)
        tube('Pedal   /   arm',curve([f(0.,0.,-21),f(0.,0.,-99),f(0.,101.,-145)],16),13.,'barrel',9)
def dash():
    G.group=GI+'/64   Dashboard'
    import fascia
    fascia.build()
    # The interior mirror is part of the windscreen sensor pod
    a=norm(X-.236*Y-.069*Z)
    f=plane([1999,0,1319],Y+.236*X,Z+.069*X)
    p=corners([(-122.,40.),(122.,40.),(109.,-42.),(-109.,-42.)],20.,9,12)
    shape('Rear view   /   enclosure',p,f,-31.,34.,'trim',6.2)
    shape('Rear view   /   reflector',offset(p,-4.4),f,1.3,4.1,'mirror',.91)
    linefn('Rear view   /   glass rim',offset(p,-4.85),f,5.21,.674,'darksteel')
    cyl('Rear view   /   sensor',f(5.,-34.,5.37),a,1.739,1.095,'blackglass',28,rad=.237)
    tube('Rear view   /   stem',curve([(1986.,0.,1326.),(1965.,0.,1377.),(2025.,0.,1408.)],22),14.4,'skirt',12)
    for sg in [-1,1]:
        rounded('Sun visor',[2031.,sg*376.,1409.],norm(Z-X*.39),X,357.,142.,23.,21.,'twill')
        rect_solid('Sun visor   /   hinge',[2094.,sg*530.,1439.],[32.,47.,20.],'dash',5.)
    rect_solid('Header   /   switch pack',[2130.,0.,1444.],[180.,233.,41.],'dash',18.,rot=(0,-.21,0))
    for sg in [-1,1]:cyl('Header   /   reading lamp',[2131.,52.*sg,1419.],Z,17.,7.,'clear',38,rad=2.)
def display(tag,c,w,h,angle):
    f=plane(c,Y,Z-X*angle)
    p=corners([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],9.7,9,11.)
    shape(tag+'   /   case',p,f,-24.,23.,'satin',3.62)
    shape(tag+'   /   machined rim',p,f,-6.,8.,'darksteel',1.5)
    shape(tag+'   /   cover',offset(p,-1.6),f,.8,2.65,'oled',.55)
    linefn(tag+'   /   bezel',offset(p,-2.),f,3.,.59,'trim')
    # The luminous surface and the polished border meet at the same level.
    from finishes import pbr
    key='Park' if tag[0]=='F' else 'Rear'
    m,n,p,out=pbr('ui'+key,'07   /   '+key+'   •   Display',(.0021,.0025,.0031),0,.109,.045,.061,.248)
    i=bpy.data.images.load(str(D/'Interfaces'/(key+'.png')),check_existing=True);i.pack()
    uv=n.node('TexCoord',-538,112,'Display coordinates')
    tex=n.node('TexImage',-328,112,'Static artwork   /   '+key,image=i,extension='EXTEND')
    n.put(tex,0,uv.outputs['UV']);n.put(p,'Emission Color',tex.outputs[0])
    from stern import brightness
    brightness(p.inputs['Emission Strength'],'Display',.461 if key=='Park' else .518)
    u,v=grid(3,3)
    q=f((u-.5)*(w-11.),(v-.5)*(h-11.),3.471)
    patch(tag+'   /   active area',q,m,guide=X,uv=np.stack((u,v),-1))
def lid(key,xc,w,dx):
    ctrl=empty('Console   /   '+key,O,G.root,'ARROWS',.038)
    title='Console   /   '+key
    G.root[title]=0.
    G.root.id_properties_ui(title).update(min=0.,max=1.,description='Slide cover open',precision=2)
    d=ctrl.driver_add('location',0).driver;d.type='SCRIPTED'
    v=d.variables.new();v.name='travel';v.type='SINGLE_PROP'
    v.targets[0].id=G.root;v.targets[0].data_path='["'+title+'"]'
    d.expression='travel * '+str(.001*dx)
    G.parent=ctrl
    rect_solid('Storage   /   '+key+' shutter',[xc,0.,673.6],[w,221.8,10.4],'gun',2.3,bs=5)
    rect_solid('Storage   /   low friction slide',[xc,0.,668.],[w-2.,222.,4.],'trim',1.3)
    a=xc+(-1 if dx>0 else 1)*(.5*w-8.)
    # A fine polished chamfer on the raised tab.
    x,y=grid(V(-5.2,-4.86,-4.13,-2.54,-.85,1.28,2.04,3.4,4.95,5.29),L(-109.65,109.65,91))
    k=abs(y)/109.65
    z=V(678.7,679.6,680.,680.26,680.41,680.85,681.29,682.63,682.57,678.)
    q=P(a-x*sign(dx),y,678.+(z[:,None]-678.)*(1.-k**5))
    patch('Storage   /   arched pull',q,'bright',guide=Z,thick=1.2,bevel=.22,weighted=False)
    G.parent=G.root
def cupwells():
    import cut
    # The two deep pockets share a butterfly opening. Fit the gasket, tapered
    # barrel, ribs and satin reveal to a single continuous boundary.
    cx=2157.
    def top(x,y,z=0):return P(cx+x,y,662.+z)
    a=L(-.98,pi+.98,102)
    half=np.c_[46.*cos(a),53.+46.*sin(a)]
    span=curve([half[-1],(-23.4,10.9),(-22.75,7.1),(-22.75,-7.1),(-23.4,-10.9),-half[0]],22)[1:-1]
    p=np.concatenate((half,span,-half,-span))
    x,y=grid(L(-88.,73.,32),L(-113.,113.,55))
    cut.chart('Cupholders   /   frame',np.stack([x,y],-1),[p],top,'gun',clean=2.6,margin=1.45,thick=3.1,bevel=.64,weighted=False)
    cut.trimring('Cupholders   /   machined rim',p,top,'bright',[(2.45,-1.12),(2.16,.20),(1.57,.51),(.49,.47),(-.25,.18),(-.79,-.38),(-.88,-1.82)],Z,both=False)
    cut.trimring('Cupholders   /   moulded well',p,top,'dash',[(.15,-.93),(-.75,-1.2),(-1.35,-1.71),(-1.9,-4.1),(-2.51,-49.),(-3.9,-70.),(-5.6,-74.),(-8.,-76.),(-11.4,-76.9)],Z,both=False)
    cut.inset('Cupholders   /   floor',cut.offset(p,-8.4),top,'seal',-76.7,both=False,step=5.)
    for sg in [-1,1]:
        c=V(cx,sg*53.,585.7)
        for j,r in enumerate(L(15.,34.,9)):
            a=arc(69)
            tube('Cupholders   /   rubber tread',c+P(r*cos(a),r*sin(a),0),.54,'seal',7,True,Z)
        for a in [.013,1.554,pi-.013]:
            k=V(cos(a),sin(a)*sg,0.)
            z,t=grid(L(0.,1.,25),L(-1.,1.,21))
            r=45.-2.*z-9.*sin(pi*z)**1.36*(1.-t*t)
            q=c+Z*(65.-57.*z[...,None])+r[...,None]*k+t[...,None]*9.6*cross(k,Z)
            patch('Cupholders   /   spring finger',q,'seal',guide=-k,thick=1.21,bevel=.55,weighted=False)
    rect_solid('Cupholders   /   cradle',[cx,0,561.],[152.,238.,46.],'dash',9.)
    for xx in [2068.,2234.]:
        rect_solid('Cupholders   /   end wall',[xx,0,570.],[7.,231.,182.],'dash',2.4)
def console():
    from finishes import pbr,rgba
    G.group=GI+'/65   Console'
    m,n,p,out=pbr('gun','07   /   Radially brushed ash',(.051,.053,.063),.618,.361,.176,.29,aniso=.44)
    uv=n.node('TexCoord',-1081,-20,'Metres')
    ax=n.node('VectorMath',-859,-20,'Hairline   /   transverse',operation='MULTIPLY')
    n.put(ax,0,uv.outputs['Object']);n.put(ax,1,(5703.,12.,5261.))
    u=n.noise(ax.outputs[0],1.,-651,-4,'Drawn grain',1.8,.32)
    n.put(p,'Base Color',n.mix(u,rgba((.027,.029,.038)),rgba((.087,.088,.099)),-249,124,'Burnish'))
    n.put(p,'Normal',n.bump(u,.143,.000018,-247,-198,'Draw marks'))
    display('Front QHD 16 in',[1744.,0,965.],366.,231.,.233)
    rect_solid('Display   /   alloy neck',[1603.,0,930.],[237.,110.,86.],'satin',18.,rot=(0,-.119,0))
    rect_solid('Display   /   mount',[1712.,0,951.],[33.,141.,88.],'trim',16.,rot=(0,-.229,0))
    # Tunnel. Continuous moulded side frames, a lower binnacle, independent
    # runners on each side and open storage below both sliding covers.
    rect_solid('Tunnel   /   deck',[2064,0,411.],[1136.,249.,126.],'skirt',37.,bs=7)
    rect_solid('Cubby   /   felt base',[1978.,0.,467.],[170.,222.,33.],'carpet',12.)
    rect_solid('Cubby   /   forward wall',[1876.,0.,539.],[19.,233.,250.],'dash',6.)
    for x,z,w,h in [(1681.,517.,359.,286.),(2404.,541.,334.,221.)]:
        rect_solid('Console   /   lower bridge',[x,0,z],[w,227.,h],'skirt',16.,bs=5)
    for sg in [-1,1]:
        ed=[(1492,382),(2378,385),(2481,387),(2590,468),(2631,535),(2595,665),(2359,677),(2272,681),(1887,681),(1843,703),(1727,806),(1543,782)]
        p=corners(ed,[24,10,51,18,27,14,11,9,16,16,20,34],10,14.)
        extrusion('Console   /   cheek',P(p[:,0],sg*112.,p[:,1]),sg*Y*22.,'dash',5.2,bs=7)
        aa=L(1869.,2293.,97)
        tube('Tunnel   /   upper reveal',P(aa,sg*116.46,679.92),1.24,'satin',12)
        rect_solid('Tunnel   /   guide',[2073.,sg*109.5,663.6],[661.,9.5,4.13],'satin',2.)
        path=curve([(1706.,sg*134.,727.),(1760.,sg*134.,692.),(1855.,sg*134.,641.),(2009.,sg*134.,627.),(2242.,sg*134.,628.),(2543.,sg*134.,632.)],93)
        tube('Tunnel   /   padded rail',path,1.3,'satin',9)
        stitch('Tunnel   /   rail seam',path+Z*4.75+sg*Y*.13,4.3,.405,'belt')
    rect_solid('Tunnel   /   rear riser',[2446.,0,694.],[400.,250.,19.2],'trim',6.4,bs=5)
    # Paired inclined phone trays. Normal points upwards and aft.
    pad=plane([1768.,0.,775.],Y,Z-X*.748)
    p=corners([(-119.,-96.),(119.,-96.),(119.,96.),(-119.,96.)],15.,11,6.)
    shape('Wireless pad   /   frame',p,pad,-22.,27.,'dash',4.5)
    shape('Wireless pad   /   soft edge',offset(p,-4.25),pad,2.4,5.67,'darksteel',2.37)
    shape('Wireless pad   /   mat',offset(p,-9.5),pad,6.01,2.34,'alc',1.04)
    # The padded rails turn into the satin runner rather than ending in space.
    for sg in [-1.,1.]:
        lip=curve([(1699.,sg*121.,849.),(1732.,sg*124.,818.),(1804.,sg*124.,732.),(1829.,sg*123.,701.),(1867.,sg*122.,684.),(1944.,sg*121.,681.)],88)
        tube('Wireless pad   /   satin rail',lip,4.62,'satin',13)
        tube('Wireless pad   /   return',lip+V(-2.,sg*5.3,-9.),9.46,'dash',15)
    rect_solid('Wireless pad   /   lower plinth',[1802.,0.,622.],[135.,226.,74.],'skirt',15.,bs=6)
    rect_solid('Wireless pad   /   foot',[1852.,0.,651.],[72.,221.,18.],'satin',5.,bs=6)
    linefn('Wireless pad   /   brightwork',offset(p,-9.4),pad,8.17,1.12,'bright')
    tube('Wireless pad   /   central ridge',pad(0,L(-86.,86.,34),7.68),4.66,'dash',14)
    p=corners([(-113.,-96.),(113.,-96.),(113.,-86.5),(-113.,-86.5)],4.,8,9.)
    shape('Wireless pad   /   stop',p,pad,-3.8,22.8,'satin',3.4)
    for sg in [-1.,1.]:
        for i in range(2):
            tube('Wireless pad   /   anti-slip rib',pad(sg*L(12.,108.,7),-90.2,12.3+i*5.3),1.,'seal',9)
    rect_solid('Wireless pad   /   floating sill',[1788.,0.,704.],[84.,234.,39.],'dash',8.)
    cupwells()
    lid('Forward bin',1967.,205.,-163.)
    lid('Cupholders',2151.,160.,145.)
    # Rolled arm pad with compound crown and two rows of stitching.
    a=V(2422.,0.,0.);u=arc(224)
    def saddle(t,r,z):
        g=(abs(cos(t))**11.+abs(sin(t))**11.)**(-1./11.)
        x=r*180.*g*cos(t);y=r*126.4*g*sin(t)
        return a+P(x,y,z+4.*(1.-(x/181.)**2)+5.9*(1.-(y/127.5)**2))
    profile=curve([(.852,693.),(.932,693.),(.992,704.),(1.,721.),(.998,746.),(.976,761.),(.952,765.),(.915,767.2),(.852,768.8),(.772,769.4)],44,style=1)
    profile=np.concatenate((V(.538,693.)[None],profile,A([(.685,770.),(.52,770.45),(.33,770.8),(.18,770.96),(.04,771.)])))
    q=saddle(u,profile[:,0,None],profile[:,1,None])
    patch('Armrest   /   bolster',q,'coal',cv=True,cap=True,reverse=True)
    for r,z in [(.965,763.65),(.928,767.06)]:
        stitch('Armrest   /   saddlery',np.vstack([saddle(u,r,z),saddle(u[:1],r,z)]),4.46,.45,'pipe')
    tube('Armrest   /   welt',saddle(u,1.,716.),.88,'dash',9,True,Z)
    # Rear climate screen and common outlet, deep black vanes and USB-C sockets.
    rear=plane([2663.,0.,649.],Y,Z-X*.341)
    angle=-np.arctan(.341)
    p=corners([(-125.,-138.),(125.,-138.),(125.,104.),(-125.,104.)],31.,11,12.)
    shape('Rear vent   /   support',p,rear,-117.,93.,'coal',16.5)
    display('Rear display',[2663.,0.,649.],216.,126.,.341)
    p=corners([(-106.,-109.),(106.,-109.),(100.,-69.),(-100.,-69.)],17.,9,7.)
    shape('Rear vent   /   surround',p,rear,-39.,36.,'satin',5.9)
    shape('Rear vent   /   outlet',offset(p,-3.),rear,-8.,5.5,'gap',1.36)
    for y in L(-99.,99.,26):
        tube('Rear vent   /   baffle',rear(y,L(-101.,-74.,5),-2.1),1.13,'skirt',7)
    for z in [-99.,-79.]:
        tube('Rear vent   /   vane',rear(L(-98.,98.,27),z,-.77),1.89,'satin',10)
    rect_solid('USB-C   /   bracket',[2618.,0.,462.],[104.,186.,94.],'skirt',23.,bs=7)
    f=plane([2670.,0.,471.],Y,Z)
    for sg in [-1,1]:
        p=corners([(-7.,-3.8),(7.,-3.8),(7.,3.8),(-7.,3.8)],3.72,7)+V(41.*sg,0)
        shape('USB-C   /   port',p,f,-2.2,2.8,'gap',1.22)
        linefn('USB-C   /   surround',p,f,.69,.39,'darksteel')
        tube('USB-C   /   tongue',f(L(-3.7,3.7,5)+41.*sg,0.,.7),.58,'skirt',7)
def door_cards():
    G.group=GI+'/67   Door trim & floor'
    rect_solid('Carpet   /   tub',[2553.,0.,324.],[2842.,1447.,86.],'carpet',29.)
    import doors
    doors.build()
    import footwell
    footwell.build()
    for sg in [-1,1]:
        rect_solid('Threshold   /   inboard return',[2471.,sg*745.,349.],[2286.,111.,107.],'skirt',23.,bs=7)
        for j in [0,1]:
            rect_solid('Threshold   /   matt inlay',[1892.+1184.*j,sg*742.,398.],[692.-225.*j,65.,11.],'satin',5.)
    import restraints
    restraints.build()
def build():
    upholstery.build();dash();steering();console();door_cards()
