"""Camera and film light choreography, 24 fps. No live Python handler."""
from form import *
from studio import camera,aim
from Cinema.dolly import shots,shot_at
from Cinema import pavilion
# Key, frame range, aim and exposure together establish the studio continuity.
# Each lighting row holds yaw, pitch, tent power, backdrop power, seat and console power.
LIGHT={
 '01': [(-22.,-5.,.042,.016,.059,.08),(-8.,2.,.312,.274,.1,.13),(8.,2.,.688,.593,.38,.32)],
 '02': [(4.,-4.,.965,.721,.29,.327),(0.,-1.,1.,.789,.36,.343),(-6.,1.,1.1,.84,.39,.36)],
 '03': [(-9.,.6,1.13,.71,.12,.16),(6.,3.,1.17,.864,.106,.192)],
 '04': [(-7.,-1.,1.087,1.,.45,.44),(-12.,-.8,.853,.97,.78,.65),(-18.,-.1,.692,.936,1.28,1.12)],
 '05A': [(-15.,-.5,1.62,.74,.255,.179),(-10.,0.,1.74,.74,.29,.221)],
 '05B': [(-10.,0.,3.42,.841,.42,.573),(-6.,1.,3.61,.883,.458,.615)],
 '06': [(-9.,-2.,.75,.493,.09,.09),(-3.,0.,.59,.384,.16,.16),(7.,3.,.516,.29,.19,.14)],
 '07': [(8.,2.,.757,.416,.315,.273),(2.,0.,.898,.606,.322,.23),(-4.,-1.,.916,.617,.347,.27)],
 '08': [(-13.,-2.,.904,.754,.33,.245),(0.,-.4,1.,.86,.41,.293),(9.,1.,1.05,.91,.438,.32)]}
def light_settings(s,frame):
    t=(frame-s.first)/(s.last-s.first)
    x=np.linspace(0.,1.,len(LIGHT[s.id]))
    return CubicSpline(x,LIGHT[s.id],bc_type='natural')(t)
def illuminate(rig,s,frame,key=False):
    yaw,pitch,power,sky,cabin,dash=light_settings(s,frame)
    turn,bright,paper,groups=rig
    turn.default_value=(0.,math.radians(pitch),math.radians(yaw))
    bright.default_value=power;paper.default_value=sky
    accent={'05A':7.9,'05B':1.83,'04':1.36}.get(s.id,.0)
    skybox=bright.id_data.nodes['Daylight'].inputs[0]
    skybox.default_value={'05A':.874,'05B':.96,'04':.153}.get(s.id,.063)
    if key:skybox.keyframe_insert('default_value',frame=frame)
    for group,k in zip(groups,[cabin,dash,accent]):
        for ob,watts in group:
            ob.energy=watts*k
            if key:ob.keyframe_insert('energy',frame=frame)
    if key:
        for v in [turn,bright,paper]:v.keyframe_insert('default_value',frame=frame)
def place(c,s,frame,key=False):
    p,q,l,f,d=s.position(frame)
    c.location=co(p);aim(c,q-p)
    a=c.data
    a.lens=l
    a.dof.use_dof=True
    a.dof.focus_distance=d;a.dof.aperture_fstop=f
    if key:
        for ob,pr in [(c,'location'),(c,'rotation_euler'),(a,'lens'),(a,'dof.focus_distance'),(a,'dof.aperture_fstop')]:
            ob.keyframe_insert(data_path=pr,frame=frame)
def key_camera(cam,shot):
    # Integer positions must match the preview. Sparse Bezier endpoints
    # would add a second ease at each cut. Linear subframes retain velocity
    # and do not swing past the authored stations during a short exposure.
    for k in range(shot.first,shot.last+1):
        place(cam,shot,k,True)
    for ob in (cam,cam.data):
        for fc in ob.animation_data.action.fcurves:
            for point in fc.keyframe_points:
                point.interpolation='LINEAR'

def color(sc):
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.25
# Multiplication per scene keeps the base vehicle's physical controls available.
FACTORS={'DRL':'Running lights','Rear light':'Red signature','Cabin light':'Ambient trim','Display':'Screens'}
def circuits(sc):
    # A context variable also permits the car to be linked or appended to
    # other scenes. Fallback gain in a scene without the cue track is one.
    for title in FACTORS.values():
        name='Film   /   '+title
        sc[name]=1.
        sc.id_properties_ui(name).update(min=0.,max=8.,soft_max=2.,precision=3,default=1.)
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree.animation_data:continue
        for f in m.node_tree.animation_data.drivers:
            d=f.driver
            if len(d.variables)!=1 or d.variables[0].type!='SINGLE_PROP':continue
            source=d.variables[0].targets[0].data_path
            ref=next((name for k,name in FACTORS.items() if source=='["'+k+'"]'),None)
            if ref is None:continue
            v=d.variables.new();v.name='scene_gain';v.type='CONTEXT_PROP'
            t=v.targets[0];t.context_property='ACTIVE_SCENE';t.data_path='["Film   /   '+ref+'"]'
            t.use_fallback_value=True;t.fallback_value=1.
            d.expression+=' * scene_gain'
def circuit_cues(sc,frame,k=None):
    if k is None:k=frame
    s=shot_at(frame)
    drl=.89
    if s.id=='01':
        drl=(.05*ease(6.,15.,frame)+.91*ease(13.,26.,frame))
    r=.837 if s.id=='06' else .943
    for name,value in zip(FACTORS.values(),[drl,r,.57 if s.id=='05B' else 1.18,2.67 if s.id=='05B' else .974]):
        sc['Film   /   '+name]=float(value)
        sc.keyframe_insert(data_path='["Film   /   '+name+'"]',frame=k)

def make_film(still):
    """Add the editable 816-frame cut without duplicating geometry or materials."""
    sc=bpy.data.scenes.new('02   /   QUICKSILVER    ·    34 s')
    sc.collection.children.link(G.car)
    rig=pavilion.create(sc)
    circuits(sc)
    color(sc)
    G.group=bpy.data.collections.new('DOLLY    /    24 fps')
    sc.collection.children.link(G.group)
    G.group.color_tag='COLOR_05'
    sc.frame_start=1;sc.frame_end=816
    sc.render.resolution_x=1920;sc.render.resolution_y=1080
    sc.render.fps=24;sc.render.fps_base=1.
    sc.render.filepath='//Output/Frames/Y_'
    sc.render.image_settings.compression=18
    sc.cycles.samples=96;sc.cycles.adaptive_threshold=.018
    sc.cycles.adaptive_min_samples=12
    sc.cycles.use_auto_tile=False;sc.render.use_persistent_data=True
    sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.36
    for s in shots:
        p,q,l,ap,d=s.position(s.first)
        cam=camera('FILM '+s.id,s.title,p,q,l,clip=.015)
        cam.data.display_size=.087 if s.id.startswith('05') else .215
        marker=sc.timeline_markers.new(s.id+'  /  '+s.title,frame=s.first)
        marker.camera=cam
        key_camera(cam,s)
        for k in range(s.first,s.last+1):
            if (k-s.first)%3==0 or k in (s.last,s.last-s.timing[-1]):
                illuminate(rig,s,k,True)
            circuit_cues(sc,k)
    ends={s.last for s in shots}
    for ob in [sc,sc.world.node_tree,rig[2].id_data]+[o for group in rig[-1] for o,_ in group]:
        if not ob.animation_data:continue
        for curve in ob.animation_data.action.fcurves:
            for pt in curve.keyframe_points:pt.interpolation='CONSTANT' if int(pt.co.x) in ends else 'LINEAR'
    sc.frame_set(798)
    sc.camera=G.cams['FILM 08']
    return sc

def complete(still):
    G.car=next(c for c in still.collection.children if c.name.startswith('MODEL Y'))
    G.root=still.objects['MODEL Y  |  Master']
    movie=make_film(still)
    # A stationary set for paint continuity, using the same camera library as the studio.
    check=bpy.data.scenes.new('03   /   Reflection stripes')
    G.scene=check;G.parent=None
    check.collection.children.link(G.car)
    check.collection.children.link(next(c for c in still.collection.children if c.name.startswith('OPTICS')))
    check.camera=next(c for c in still.objects if c.type=='CAMERA' and c.name.startswith('03 '))
    pavilion.stages.setup(check,9)
    check.view_settings.exposure=-1.31
    bpy.context.window.scene=movie
    movie.frame_set(798)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.clip_start=.006;space.clip_end=300
                space.overlay.show_overlays=False
                space.shading.type='SOLID';space.shading.color_type='MATERIAL'
                space.shading.light='STUDIO';space.shading.studio_light='paint.sl'
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=9
    bpy.context.view_layer.update()
    return movie
