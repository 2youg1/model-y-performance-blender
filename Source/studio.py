"""Lens library, physical light stages, Cycles proofing and delivery scenes."""
from form import *
import finishes
def aim(o,vec,track='-Z',up='Y'):
    q=Vector(vec).to_track_quat(track,up)
    o.rotation_euler=q.to_euler()
    return o
def camera(key,name,p,at,lens=60,scale=None,shift=(0,0),clip=.04,group=None):
    dat=bpy.data.cameras.new(name);dat.lens=lens
    o=obj(key+'   /   '+name,dat,p,None,group)
    aim(o,A(at)-A(p));dat.dof.focus_distance=mag(A(at)-A(p))*.001
    dat.dof.aperture_fstop=9;dat.dof.aperture_blades=9
    dat.clip_start=clip;dat.clip_end=300.
    dat.sensor_width=36;dat.display_size=.27
    dat.shift_x,dat.shift_y=shift
    if scale is not None:dat.type='ORTHO';dat.ortho_scale=scale
    G.cams[key]=o
    return o
def cameras():
    G.cams={}
    G.lenses=bpy.data.collections.new('OPTICS    /    Camera library')
    G.scene.collection.children.link(G.lenses);G.group=G.lenses;G.parent=None
    camera('01','Front three-quarter',(-4210,-6480,2045),(2220,-5,744),61.)
    camera('02','Rear three-quarter',(9090,-6080,1975),(2595,-23,775),60.)
    camera('03','Side elevation',(2398,-9800,901),(2398,0,810),62.)
    camera('04','Bow   /   low',(-7710,0,934),(2330,0,760),82.)
    camera('05','Stern   /   low',(9770,0,942),(2398,0,778),54.)
    camera('06','Glasshouse',(-2550,-4470,7100),(2300,0,665),52.)
    camera('07','Arachnid 2.0',(-68,-2765,685),(916,-935,367),52.)
    camera('08','Optical signature',(-1170,-2010,1135),(301,-596,686),67.)
    camera('09','Performance badge',(6360,-1475,1150),(4645,-409,913),75.)
    camera('10','Profile   /   orthographic',(2398,-7400,806),(2398,0,806),65,5.45)
    camera('11','Bow   /   orthographic',(-5850,0,820),(2398,0,820),65,3.35)
    camera('12','Stern   /   orthographic',(8200,0,820),(2398,0,820),65,3.35)
    camera('13','Plan   /   orthographic',(2398,0,10120),(2398,0,0),65,5.45)
    camera('14','Coach line',(-2430,-8400,1345),(2290,0,734),60.)
    camera('15','Frontal   /   long lens',(-6060,-4300,1350),(2120,-101,799),70)
    camera('16','Seat pair',(1665,0,1140),(2440,0,1010),15.,clip=.02)
    camera('17','Cockpit',(2270,95,1240),(1430,-100,865),16.,clip=.03)
    camera('18','Leather study',(1738,18,1248),(2380,-392,1191),54.,clip=.025)
    camera('19','Rear lamps',(8040,4810,1460),(2780,-26,746),48.)
    camera('20','Mirror detail',(824,-2064,1347),(1605,-934,1056),63.)
    camera('21','Studio reference',(-3736,-6510,1129),(1886,0,974),62.46)
    camera('22','Long silhouette',(-3950,-7050,1280),(1995,0,830),61.4)
    camera('23','Front wheel  /  orthographic',(895,-3150,389),(895,0,389),40,1.546)
    camera('24','Performance signature',(5512,905,879),(4743,536,746),113.)
    camera('25','Rear optic   /   return',(6032,1380,1016),(4684,448,931),95.)
    camera('26','Lower aero',(6732,-1835,454),(4623,-245,512),55.)
    G.scene.camera=G.cams['01']
def configure(sc):
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
    sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
    sc.render.fps=24;sc.render.film_transparent=False
    sc.cycles.samples=256;sc.cycles.preview_samples=24;sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.012;sc.cycles.adaptive_min_samples=16
    sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.max_bounces=12;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=6;sc.cycles.transmission_bounces=10
    sc.cycles.transparent_max_bounces=12;sc.cycles.sample_clamp_indirect=7.0
    sc.cycles.caustics_reflective=True;sc.cycles.caustics_refractive=False
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='16'
    sc.render.filepath='//Output/'+sc.name[:2]+'_'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.88
    sc.render.use_persistent_data=False
    sc.cycles.use_auto_tile=True;sc.cycles.tile_size=1024
    sc.world=bpy.data.worlds.new('Environment    /    '+sc.name[:2])
    sc.world.use_nodes=True
def light(name,p,at,w,h,power,col=(1,1,1),spread=155):
    d=bpy.data.lights.new(name,'AREA');d.shape='RECTANGLE'
    d.energy=power;d.size=w;d.size_y=h;d.color=col;d.spread=math.radians(spread)
    o=obj(name,d,p,None);o.visible_shadow=False
    return aim(o,A(at)-A(p))
def build_stages():
    import stages
    cameras()
    stages.setup(G.scene,0,0.)
def viewport():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active
                a.clip_start=.008;a.clip_end=500
                a.shading.type='SOLID';a.shading.color_type='MATERIAL';a.shading.light='STUDIO'
                a.shading.studio_light='paint.sl'
                a.shading.show_cavity=True;a.shading.cavity_type='WORLD'
                a.shading.curvature_ridge_factor=1.3
                a.overlay.show_overlays=False
                a.region_3d.view_distance=6.8
                a.region_3d.view_location=(0,0,.76)
                a.region_3d.view_rotation=G.cams['01'].rotation_euler.to_quaternion()
                a.region_3d.view_perspective='PERSP'
    bpy.context.view_layer.update()
