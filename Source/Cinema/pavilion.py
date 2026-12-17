"""Dimmable studio with a gradient sweep and an angular lighting panorama."""
from form import *
from studio import light,configure,aim
from finishes import rgba
import stages

def silk(width=2048):
    # Latitude / longitude at texel centres, in linear scene-referred radiance.
    h=width//2
    el=((np.arange(h,dtype=np.float32)+.5)*180./h-90.)[:,None]
    az=(180.-(np.arange(width,dtype=np.float32)+.5)*360./width)[None,:]
    c=np.zeros((h,width,4),np.float32);c[:,:,3]=1.
    def bell(t):return np.exp(-t*t)
    def ramp(t,side,fade):
        return .5*(1.-np.tanh((abs(t)-side)/fade))
    def add(t,rgb):
        c[:,:,:3]+=np.asarray(t)[:,:,None]*np.asarray(rgb,np.float32)
    def delta(a):return np.mod(az-a+180.,360.)-180.
    def panel(a,alt,width,height,hard,powr,col=(1.,1.,1.),slope=0,rake=0):
        x=delta(a)
        z=el-alt-slope*x
        shape=ramp(x,width*.5,hard)*ramp(z,height*.5,hard)
        if rake:shape*=np.clip(.5-z*rake/height,.027,1.)
        add(shape*powr,col)
    # General fill, brushed aluminium bounce, paper and unbleached muslin
    cool=(.718,.846,1.);silk=(.941,.964,1.);chalk=(1.,.955,.879)
    add(.008+.021*bell((el-17.)/32.)+.016*bell((el+14.)/12.),cool)
    add(.24*bell((el-73.)/23.),silk)
    add(.13*bell((el-19.)/27.)*bell(delta(-98.)/61.),silk)
    add(.23*bell((el-49.)/28.)*bell(delta(112.)/52.),chalk)
    add(.28*bell((el-16.)/15.)*bell(delta(-6.)/32.),cool)
    add(.33*bell((el-45.)/18.)*bell(delta(172.)/39.),silk)
    # Broad upper perimeter bank and a slender strip behind the two roof lights.
    panel(138.,42.,82.,29.,6.44,7.04,silk,.082,.937)
    panel(117.,13.,62.,12.,3.92,4.15,chalk,-.061,1.)
    panel(-154.,36.,73.,31.,6.34,3.74,chalk,.245,1.)
    panel(-91.,38.,63.,19.,5.42,5.93,silk,.178,-.872)
    panel(-14.,51.,94.,25.,6.61,3.14,silk,-.066,1.)
    panel(23.,59.,109.,17.,4.9,3.61,cool,-.139,1.)
    panel(168.,69.,111.,14.4,2.83,4.44,chalk,-.12,.95)
    panel(86.,57.,113.,7.22,1.82,3.71,silk,.07,.84)
    # Long low graduated returns. Keep unbroken negative fill across
    # the centre of the windshield and a true dark line at the rocker.
    add(.73*bell((el-21.)/9.)*bell(delta(53.)/19.),silk)
    panel(-48.,10.8,98.,10.61,2.43,10.07,silk,.06,1.)
    panel(-98.,3.,73.,9.,1.91,3.26,silk,-.075,.922)
    panel(-24.,-9.,73.,7.49,2.63,2.78,cool,-.184,-.84)
    panel(-87.,-13.,45.,7.,2.26,2.82,cool,.033,.837)
    panel(-11.,23.,34.,14.,3.63,2.36,chalk,.184,.942)
    panel(-72.,31.,28.,22.,5.54,3.06,chalk,-.038,.92)
    panel(5.,-.45,31.,7.21,2.68,3.11,chalk,.086,.982)
    panel(139.,-9.,77.,6.,1.8,2.61,cool,.025,-.85)
    panel(134.,27.3,89.,14.41,3.38,4.75,silk,-.131,.831)
    panel(87.,12.,41.,8.4,1.97,1.98,chalk,-.238,1.)
    panel(17.,5.,41.,6.21,.958,4.61,cool,-.02,1.)
    panel(-109.,19.,21.,6.82,1.33,7.24,chalk,-.38,.92)
    # Narrow low-level boards closest to the wheel centres.
    panel(-134.,19.,10.,28.,2.06,5.73,cool,-.121,.86)
    panel(-84.,13.,11.,32.,2.14,6.3,silk,.131,.607)
    # Seam-free cap above the car
    k=ease(76.,89.,el)
    c[:,:,:3]=mix(c[:,:,:3],A([2.11,2.145,2.23]),k[:,:,None])
    im=bpy.data.images.new('Cinema   /   Floating silks',width=width,height=h,float_buffer=True,alpha=False)
    im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(c.ravel());im.update()
    im.file_format='OPEN_EXR';im.pack()
    return im
def surround(sc):
    floor=stages.cove(sc,'Pavilion',(.028,.031,.039),(.324,.347,.399),(.005,.006,.009),.257,.213)
    nt=floor.data.materials[0].node_tree
    horizon=nt.nodes['Horizon graduation']
    horizon.inputs[1].default_value=-.621;horizon.inputs[2].default_value=3.49
    return nt.nodes['Background paper'].inputs[1]
def fills():
    groups=[[],[]]
    rig=[
       ('Front window',(1922,715,1410),(2041,-251,724),1.13,.49,15.,(1.,.944,.904)),
       ('Headliner',(2660,0,1556),(1675,-182,827),1.25,.684,9.,(.916,.958,1.)),
       ('Main',(1694,-578,1320),(2483,-231,876),.66,.46,6.,(.994,.987,1.)),
       ('Sports seat return',(3254,-329,1390),(2244,-217,1045),.164,.86,6.,(.78,.901,1.)),
       ('Controls',(2262,-617,1326),(1934,-421,901),.466,.208,5.42,(.98,.99,1.)),
       ('Window switches',(2084,-11,1193),(1908,-691,763),.46,.34,3.73,(.97,.952,.94)),
       ('Tunnel',(2676,338,1132),(2276,73,517),.43,.42,3.46,(.829,.89,1.)),
       ('Footwell',(1960,334,746),(1430,-113,480),.576,.15,.864,(.806,.854,1.)),
       ('Second row',(3326,-79,1224),(2901,-114,523),.93,.33,7.64,(.94,.954,1.))]
    for j,x in enumerate(rig):
        o=light(*x)
        o.visible_glossy=False;o.visible_transmission=False;o.visible_camera=False
        groups[int(j>3)].append((o.data,x[-2]))
    projector=light('Cut silk',(2227.,679.,1434.),(2422.,-351.,1179.),.086,.312,1.,(.936,.971,1.),75.)
    projector.visible_glossy=False;projector.visible_transmission=False;projector.visible_camera=False
    groups.append([(projector.data,1.)])
    return groups
def create(sc):
    configure(sc)
    G.scene=sc;G.cams={};G.parent=None
    G.group=bpy.data.collections.new('STAGE    /    Pavilion')
    sc.collection.children.link(G.group);G.group.color_tag='COLOR_04'
    stages.illuminate(sc,silk())
    sc.world.cycles.sampling_method='MANUAL';sc.world.cycles.sample_map_resolution=512
    n=sc.world.node_tree.nodes
    # The neutral photographic plate is used as radiance. It is not a screen
    # overlay. The seat grille and glass continue to refract actual rays.
    from finishes import Nodes
    tree=Nodes(sc.world.node_tree)
    xy=tree.node('Mapping',-816,-278,'Court rotation',218)
    tree.put(xy,0,n['Environment coordinates'].outputs['Generated'])
    xy.inputs['Rotation'].default_value=(0.,0.,.49)
    sky=tree.node('TexEnvironment',-510,-313,'Loading court',225)
    image=bpy.data.images.load(str(D/'Radiance'/'overcast_industrial_courtyard_4k.hdr'),check_existing=True)
    if not image.packed_file:image.pack()
    sky.image=image;sky.interpolation='Linear'
    tree.put(sky,0,xy.outputs[0])
    grey=tree.mix(1.,sky.outputs[0],rgba((1.206,1.,.798)),-222,-372,'Overcast balance','MULTIPLY')
    skyblend=tree.mix(.0,n['Radiance texture'].outputs[0],grey,22,-127,'Daylight')
    n['Exposure  /  W'].location=(291,95);n['World'].location=(534,90)
    tree.put(n['Exposure  /  W'],0,skyblend)
    return (n['Rig rotation  •  Z'].inputs['Rotation'],n['Exposure  /  W'].inputs[1],surround(sc),fills())
