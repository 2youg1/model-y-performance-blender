"""Close-up lab. Reuses the exact film generator, but resolves its height as a mesh.
1 scene unit = 1 mm. The full vehicle uses 1 unit = 1 m. No third-party meshes.
"""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from form import *
import coating,skin,stern,studio
from finishes import Nodes,new,pbr,rgba
RES=int(os.getenv('PANEL_GRID','1671'))
HERE=D.parent
EC=A([1.3456,1.0109,.6719])
EXT=A([7.3619,6.6157,5.5869])
ETA=1.51
def make_scene(sc,n,label):
    sc.name=f'{n:02d}   /   '+label
    studio.configure(sc)
    sc.unit_settings.scale_length=.001;sc.unit_settings.length_unit='MILLIMETERS'
    sc.cycles.caustics_refractive=True
    sc.cycles.caustics_reflective=True;sc.cycles.blur_glossy=0.
    sc.cycles.samples=160;sc.cycles.use_denoising=False
    sc.cycles.sample_clamp_indirect=0.;sc.cycles.use_adaptive_sampling=False
    sc.render.resolution_x=2048;sc.render.resolution_y=1152;sc.render.resolution_percentage=100
    sc.view_settings.exposure=0.
    sc.render.filepath='//Lab/'+sc.name[:2]+'_'
    sc.render.image_settings.color_mode='RGB'
    G.group=bpy.data.collections.new(sc.name[7:])
    sc.collection.children.link(G.group)
    G.parent=None;G.scene=sc
    return sc
def blank_world(sc):
    t=sc.world.node_tree;t.nodes.clear()
    return Nodes(t)
def target_camera(sc,name,eye,at,up,width,ortho=True):
    c=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,c);G.group.objects.link(o)
    n=norm(eye-at);x=norm(cross(up,n));y=cross(n,x)
    o.matrix_world=Matrix(np.array([x,y,n]).T.tolist()).to_4x4()
    o.location=eye
    if ortho:c.type='ORTHO';c.ortho_scale=width
    else:c.lens=36*mag(eye-at)/width
    c.clip_start=.0001;c.clip_end=1000.
    c.sensor_width=36.;c.display_size=.16;c.dof.focus_distance=mag(eye-at)
    sc.camera=o
    return o
def frame(q):
    m,n,_=q.shape
    a=q[m//2,n//2]
    b=norm(q[m//2+1,n//2]-q[m//2-1,n//2])
    c=norm(q[m//2,n//2+1]-q[m//2,n//2-1])
    z=norm(cross(b,c))
    return a,b,norm(cross(z,b)),z
def shell(a,shape):
    m,n=shape
    ids=np.arange(m*n).reshape(m,n)
    return np.r_[ids[:-1,0],ids[-1,:-1],ids[:0:-1,-1],ids[0,:0:-1]]
def mm_mesh(name,v,f,material=None,smooth=True):
    d=bpy.data.meshes.new(name)
    a=A(v,dtype=np.float32).reshape(-1,3)
    d.vertices.add(len(a));d.vertices.foreach_set('co',np.ascontiguousarray(a.ravel()))
    if isinstance(f,tuple):
        q=np.concatenate([x.ravel() for x in f]).astype(np.int32)
        starts=np.insert(np.repeat([x.shape[1] for x in f],[len(x) for x in f]).cumsum()[:-1],0,0)
        d.loops.add(q.size);d.polygons.add(len(starts))
        d.loops.foreach_set('vertex_index',q)
        d.polygons.foreach_set('loop_start',starts.astype(np.int32))
        d.update(calc_edges=True)
    elif type(f) is np.ndarray:
        q=A(f,np.int32)
        d.loops.add(q.size);d.polygons.add(len(q))
        d.loops.foreach_set('vertex_index',np.ascontiguousarray(q.ravel()))
        d.polygons.foreach_set('loop_start',np.arange(0,q.size,q.shape[1],dtype=np.int32))
        d.update(calc_edges=True)
    else:
        d.clear_geometry()
        d.from_pydata(a.tolist(),[],f);d.update()
    if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),bool))
    if material:d.materials.append(material)
    o=bpy.data.objects.new(name,d);G.group.objects.link(o)
    return o
def source_origin():
    # Same local origin used by form.mesh when making the painted liftgate component.
    q,_=stern.lower_panel(0)
    p=q.reshape((-1,3))
    return (p.min(0)+p.max(0))*.5
def specimen_source(nx,ny,w=33.,h=20.,u0=621.,z0=742.):
    # A patch immediately outboard of the badge, clear of the seam and inlay.
    u,z=grid(L(u0-w*.5,u0+w*.5,nx),L(z0-h*.5,z0+h*.5,ny))
    q=stern.back(u,z)
    qu=np.gradient(q,axis=0,edge_order=2);qv=np.gradient(q,axis=1,edge_order=2)
    return q,norm(cross(qu,qv))
def phase_screen(sc,N,Xt,Yt):
    # The environment varies across the nominal specular direction. Moving its
    # angular offset sweeps the reflection over the patch. Uniform along its long axis.
    n=coating.Graph(sc.world.node_tree);n.t.nodes.clear()
    pos=n.node('TexCoord',-1571,314,'World direction')
    key=norm(Xt*.83+Yt*.558)
    d=n.vec('DOT_PRODUCT',pos.outputs['Generated'],key,-1291,304,'Reflection angle')
    dot=n.vec('DOT_PRODUCT',pos.outputs['Generated'],N,-1291,-106,'Front / back')
    pos=n.math('ADD',d,.0,-1060,313,'Sweep offset')
    f=n.node('MapRange',-816,383,'Angular window',clamp=True)
    for i,val in enumerate([pos,-.077,.077,0.,1.]):n.put(f,i,val)
    light=n.ramp(f.outputs[0],[(0.,.045),(.094,.045),(.098,9.),(.14,9.),(.144,.045),(.257,.045),
        (.262,1.8),(.335,1.8),(.34,.045),(.461,.045),(.465,18.),(.578,18.),(.582,.045),
        (.725,.045),(.73,5.),(.75,5.),(.755,.045),(.881,.045),(.885,2.7),(.962,2.7),(.966,.045),(1.,.045)],
        -549,372,'Banded radiance   /   fixed exposure','LINEAR')
    on=n.math('GREATER_THAN',dot,.71,-555,-153,'Emitter side')
    light=n.mix(on,rgba(.045),light,-214,191,'Black flag')
    bg=n.node('Background',116,226,'Calibrated environment')
    n.put(bg,0,light);n.put(bg,1,1.)
    n.put(n.node('OutputWorld',390,260),0,bg.outputs[0])
    sc.world.cycles.sampling_method='NONE'
def macro_lacquer():
    m=coating.quicksilver()
    # These two node trees normally read part coordinates in metres. In this
    # specimen the surface has been lifted directly out of the full vehicle.
    # Use the same undeformed local points encoded in the original unit.
    for tree in list(bpy.data.node_groups):
        if not tree.name.startswith(('QS    /    01','QS    /    07')):continue
        tx=next(node for node in tree.nodes if node.type=='TEX_COORD')
        a=tree.nodes.new('ShaderNodeAttribute');a.attribute_name='Part metres'
        a.location=tx.location;a.label='From full-scale liftgate'
        for link in list(tx.outputs['Object'].links):
            tree.links.new(a.outputs['Vector'],link.to_socket)
        tree.nodes.remove(tx)
    film=m.node_tree.nodes.get('QUICKSILVER   /   Film controls')
    # With resolved geometric relief set the normal contribution to zero.
    film.inputs['Waviness · µm'].default_value=0.
    return m,film
def surface_patch():
    sc=make_scene(bpy.context.scene,1,'Clear-film surface   •   1 mm')
    m,f=macro_lacquer()
    nx=RES;ny=round(RES*20/33)//2*2+1
    o=source_origin()
    q,n=specimen_source(nx,ny)
    p=q-o
    a,ex,ey,ez=frame(q)
    print('Field origin',o,'sample',a,'normal',ez,flush=True)
    values=skin.surface(p,n)
    h=values[...,0]
    v=q-a
    d=h[...,None]*n*.001
    ob=mm_mesh('Liftgate sample   /   real relief',v,gridface(nx,ny),m)
    pa=ob.data.attributes.new('Part metres','FLOAT_VECTOR','POINT')
    pa.data.foreach_set('vector',np.ascontiguousarray((p*.001).ravel(),np.float32))
    height=ob.data.attributes.new('Height in micrometres','FLOAT','POINT')
    height.data.foreach_set('value',np.ascontiguousarray(h.ravel(),np.float32))
    ob.shape_key_add(name='Smooth   /   macroscopic form')
    for label,k in [('Clear film   /   1×',1.),('Inspection   /   add 250×',250.)]:
        key=ob.shape_key_add(name=label,from_mix=False)
        key.data.foreach_set('co',np.ascontiguousarray((v+d*k).ravel(),np.float32))
        key.value=float(k==1.)
    ob['Specimen origin · mm']=a.tolist()
    ob['RMS (µm)']=float(h.std());ob['Minimum (µm)']=float(h.min());ob['Maximum (µm)']=float(h.max())
    ob['Grid step (µm)']=float(mag(q[nx//2+1,ny//2]-a)*1000.)
    ob['Mode']='Keep the inspection key at zero for optical comparisons. The 1× key is the physical surface.'
    print('Patch size',nx,ny,'Step',ob['Grid step (µm)'],'µm, RMS',h.std(),h.min(),h.max(),flush=True)
    target_camera(sc,'A   /   Surface   •   28 mm',ez*42,np.zeros(3),ey,28.)
    phase_screen(sc,ez,ex,ey)
    sc.world.cycles.sampling_method='NONE'
    sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.look='None'
    sc.view_settings.exposure=.02
    sc.cycles.max_bounces=3;sc.render.resolution_x=1792;sc.render.resolution_y=1008
    return sc
def save(path):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress='QUICK' not in os.environ)
def test_patch(sc,tag):
    ob=next(o for o in sc.objects if o.type=='MESH' and o.data.shape_keys)
    key=ob.data.shape_keys.key_blocks[1]
    f=ob.data.materials[0].node_tree.nodes.get('QUICKSILVER   /   Film controls')
    sc.render.resolution_x=int(os.environ.get('WIDTH','896'))
    sc.render.resolution_y=round(sc.render.resolution_x*.5625)
    sc.cycles.samples=int(os.environ.get('N','12'));sc.render.use_persistent_data=True
    for j in os.environ.get('STEPS','0,1,2').split(','):
        key.value=float(j=='1')
        f.inputs['Waviness · µm'].default_value=skin.band_rms() if j=='2' else 0.
        sc.render.filepath=str(tag)+'_'+j+'.png'
        bpy.ops.render.render(write_still=True,scene=sc.name)
def solid(name,q,z0,mat):
    # Closed slab with smooth upper surface and distinct flat sides.
    nx,ny=q.shape[:2]
    b=shell(0,(nx,ny));u=nx*ny
    ix=np.arange(len(b))+u
    flat=q.reshape(-1,3)[b].copy();flat[:,2]=z0
    v=np.vstack((q.reshape(-1,3),flat,[0.,0.,z0]))
    top=gridface(nx,ny)
    sides=np.stack((b,ix,np.roll(ix,-1),np.roll(b,-1)),1)
    base=np.stack((np.roll(ix,-1),ix,0*ix+len(v)-1),1)
    ob=mm_mesh(name,v,(top,sides,base),mat,False)
    sm=np.zeros(len(ob.data.polygons),bool);sm[:len(top)]=True
    ob.data.polygons.foreach_set('use_smooth',sm)
    return ob
def slab(name,w,h,z0,z1,mat):
    u,v=grid(L(-w/2,w/2,2),L(-h/2,h/2,2))
    return solid(name,P(u,v,z1),z0,mat)
def film_materials():
    # Index ratios refer to incidence from the binder, not air.
    m,n,t=new('al','Sample   /   Aluminium in resin',(.86,.88,.90),1.,.276)
    p=n.node('BsdfMetallic',137,199,'Al    /    complex index in binder',277,fresnel_type='PHYSICAL_CONDUCTOR',distribution='GGX')
    n.put(p,'IOR',EC/ETA);n.put(p,'Extinction',EXT/ETA);n.put(p,'Roughness',.276)
    n.put(t,0,p.outputs[0])
    m['Data']='Rakić 1995. Approx. wavelengths 616, 549, 461 nm. Relative to n = 1.51.'
    m['Film']='An effective microfacet width represents sub-platelet texture.'
    g,n,t=new('clear','Sample   /   Air–clear interface',(.77,.9,.93),0.,math.sqrt(coating.ALPHA))
    p=n.node('BsdfGlass',69,163,'Outer surface  /  clear and base binder',279,distribution='GGX')
    n.put(p,'Color',rgba(1.));n.put(p,'IOR',ETA);n.put(p,'Roughness',math.sqrt(coating.ALPHA));n.put(t,0,p.outputs[0])
    b,n,t=new('abs','Sample   /   Tinted basecoat   •   19 µm',(.14,.15,.17))
    b.cycles.homogeneous_volume=True
    p=n.node('VolumeAbsorption',106,-60,'Attenuation  /  per mm',258)
    density=35.
    from platelets import FILM
    optical=A([.292,.276,.269])
    n.put(p,'Color',rgba(1.-optical/(.0005*FILM*density)));n.put(p,'Density',density);n.put(t,'Volume',p.outputs[0])
    b['Mid-film optical depth']=optical.tolist()
    h,n,t=new('primer','Sample   /   Opaque ground',(.114,.121,.134))
    p=n.node('BsdfDiffuse',54,145,'Opaque backing',245);n.put(p,'Color',rgba((.114,.121,.134)));n.put(t,0,p.outputs[0])
    return m,g,b,h
def sample_world(sc):
    n=coating.Graph(sc.world.node_tree);n.t.nodes.clear()
    pos=n.node('TexCoord',-1412,271,'World')
    d=pos.outputs['Generated']
    sky=n.vec('DOT_PRODUCT',d,Z,-1112,-227,'Altitude')
    t=n.math('MAXIMUM',0.,sky,-909,-114)
    g=n.ramp(t,[(0.,(.072,.082,.111)),(.37,(.133,.141,.174)),(.72,(.34,.38,.435)),(1.,(.46,.5,.576))],-701,-220,'Dome')
    pole=n.vec('DOT_PRODUCT',d,norm(V(-.308,.094,1.)),-1112,480,'Lamp direction')
    s=n.node('MapRange',-876,520,'Lamp aperture',clamp=True)
    for i,k in enumerate([pole,cos(.179),cos(.135),0.,1.]):n.put(s,i,k)
    a=n.mix(s.outputs[0],g,rgba([56.,52.,48.]),-291,331,'Round source','ADD')
    # Soft long side card.
    d2=n.vec('DOT_PRODUCT',d,norm(V(.71,-.23,1.)),-1104,60,'Card direction')
    b=n.node('MapRange',-882,161,'Card width',clamp=True)
    for i,k in enumerate([d2,cos(.31),cos(.224),0.,1.]):n.put(b,i,k)
    val=n.mix(b.outputs[0],a,rgba([2.9,3.72,5.08]),-46,145,'Cool bounce','ADD')
    bg=n.node('Background',209,227,'Illumination');n.put(bg,0,val);n.put(bg,1,1.)
    n.put(n.node('OutputWorld',483,223),0,bg.outputs[0])
    sc.world.cycles.sampling_method='NONE'
def microcell():
    import platelets as plt
    sc=make_scene(bpy.data.scenes.new('Microscope'),2,'Metallic basecoat   •   1 mm')
    m,g,b,h=film_materials()
    p,s,c=plt.geometry()
    stats=plt.stats()
    ob=mm_mesh('02   /   Aluminium platelets   •   %d'%stats['count'],p,(s,c),m,False)
    # Preserve the broad faces, avoid bending the reflected lobe around the rim.
    shade=np.ones(len(s)+len(c),bool)
    shade[:len(s)].reshape((-1,5,16))[:,1:4,:]=False
    ob.data.polygons.foreach_set('use_smooth',shade)
    for k,value in stats.items():ob[k]=value
    print('MICRO',stats,flush=True)
    w=plt.W*.001;h0=plt.H*.001;th=plt.FILM*.001
    a,ex,ey,ez=frame(specimen_source(3,3)[0])
    o=source_origin()
    x,y=grid(L(-w*.5,w*.5,285),L(-h0*.5,h0*.5,189))
    v=(a-o)+x[...,None]*ex+y[...,None]*ey
    dz=skin.surface(v,ez)[...,0]
    top=(plt.CLEAR+dz-dz.mean())*.001
    coat=solid('01   /   Resin envelope   •   clear 50 µm',P(x,y,top),-th-.00055,g)
    coat['Mean clear thickness (µm)']=plt.CLEAR
    coat['Description']='Air interface + optically continuous binder. Below 0 the tint volume shares this binder.'
    binder=slab('03   /   Pigment absorption   •   19 µm',w-.0006,h0-.0006,-th,0.,b)
    backing=slab('04   /   Opaque backing',w-.0004,h0-.0004,-th-.002,-th-.000215,h)
    sample_world(sc)
    target_camera(sc,'C   /   Macro   •   260 µm',V(-.21,.01,1.4),V(.02,-.06,0),Y,.26)
    target_camera(sc,'D   /   Edge   •   360 µm',V(.11,-1.7,.32),V(0.,-.731,.013),Z,.36)
    target_camera(sc,'B   /   Distribution   •   1.4 mm',V(.105,.008,2.4),V(0.,0.,0.),Y,1.4)
    sc.cycles.max_bounces=13;sc.cycles.glossy_bounces=9;sc.cycles.transmission_bounces=12
    sc.cycles.samples=256;sc.view_settings.exposure=-.2
    return sc
def proof_chip(sc,tag):
    sc.render.resolution_x=int(os.environ.get('CHIPW','608'))
    sc.render.resolution_y=round(sc.render.resolution_x*.5625)
    sc.cycles.samples=int(os.environ.get('CHIPN','20'));sc.render.use_persistent_data=True
    for j in os.environ.get('CHIPCAMS','B,C,D').split(','):
        sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(j+' '))
        sc.render.filepath=str(tag)+'_'+j+'.png'
        bpy.ops.render.render(write_still=True,scene=sc.name)
def lab_reset():
    G.reset()
    bpy.data.collections.remove(G.car)
    bpy.data.objects.remove(G.root,do_unlink=True)
    for child in G.cols.values():bpy.data.collections.remove(child)
    G.cols={};G.group=None
def lab_views(sc):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            a=area.spaces.active
            a.clip_start=.0001;a.clip_end=500.
            a.shading.type='SOLID';a.shading.color_type='MATERIAL'
            a.shading.light='STUDIO';a.shading.studio_light='paint.sl'
            a.overlay.show_overlays=False
            a.region_3d.view_perspective='CAMERA'
            a.region_3d.view_distance=30.
            a.region_3d.view_camera_zoom=10.
    bpy.context.view_layer.update()
if __name__=='__main__':
    lab_reset()
    sc=surface_patch()
    sc2=microcell()
    lab_views(sc)
    save(os.getenv('LAB_PATH',str(HERE/'Paint_Lab.blend')))
    if 'CHIP' in os.environ:proof_chip(sc2,os.environ['CHIP'])
    if 'PREVIEW' in os.environ:test_patch(sc,os.environ['PREVIEW'])
