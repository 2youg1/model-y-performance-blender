"""Virtual goniometer. Renders an array of planar samples with independent tilt.
No objects illuminate or occlude each other. EXR data are linear, without a view transform.
"""
from pathlib import Path
import os,sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from form import *
from coating import quicksilver
import OpenEXR
from projection import COAT,DYE,target
from physical import *
from transport import coefficients
from projection import approx, prepare
G.reset();sc=G.scene
outdir=Path(os.environ.get('OUT','output')).resolve()
outdir.mkdir(exist_ok=True,parents=True)
tag=os.getenv('TAG', 'production' if 'REAL' in os.environ else 'level')
def make(name,kind):
    block=getattr(bpy.data,kind).new(name) if kind=='cameras' else bpy.data.lights.new(name,'SUN')
    ob=bpy.data.objects.new(name,block)
    sc.collection.objects.link(ob)
    return ob,block
m=quicksilver()
node=m.node_tree.nodes.get('QUICKSILVER   /   Film controls')
if not 'REAL' in os.environ:
    node.inputs['Waviness · µm'].default_value=0.
    node.inputs['Sample fraction'].default_value=0.
sc.render.engine='CYCLES';sc.render.threads_mode='FIXED';sc.render.threads=2
sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False
sc.cycles.max_bounces=2;sc.cycles.sample_clamp_direct=0.;sc.cycles.blur_glossy=0
sc.world=bpy.data.worlds.new('Hemisphere');sc.world.use_nodes=True
bk=sc.world.node_tree.nodes.get('Background');bk.inputs[0].default_value=(1,1,1,1)
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';sc.render.image_settings.color_mode='RGB'
angles=np.r_[np.arange(-89,89.01,1.)]
n=len(angles)
p=0.008
w=int(os.getenv('W','8'))
cam,c=make('Radiometer','cameras');cam.location=(0.,0.,2.)
c.type='ORTHO';c.ortho_scale=n*p
sc.camera=cam;sc.render.resolution_x=n*w;sc.render.resolution_y=w
lamp,light=make('Collimated source','lights');light.angle=0.
vx=[];ff=[]
for j,a in enumerate(np.radians(angles)):
    x=(j-n//2)*p
    for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
        vx.append((x+.498*p*u,p*v,-.498*p*u*np.tan(a)))
    ff.append(tuple(range(4*j,4*j+4)))
g=bpy.data.meshes.new('Tilts');g.from_pydata(vx,[],ff)
panels=bpy.data.objects.new('Specimen',g)
panels.visible_diffuse=False;panels.visible_glossy=False;panels.visible_transmission=False;panels.visible_shadow=False;sc.collection.objects.link(panels)
panels.data.materials.append(m)
sc.render.filter_size=.75
save=outdir/(tag+'-specimen.blend')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(save))
bpy.ops.wm.open_mainfile(filepath=str(save))
sc=bpy.context.scene
bk=sc.world.node_tree.nodes.get('Background')
lamp=sc.objects['Collimated source'];light=lamp.data
a=np.radians(angles)
cyc=np.load(base/'solution.npy')
def simulate(angles,sun):
    # External ray angles relative to each sample normal
    i,o=np.radians([sun-angles,-angles])
    ci=cos(i);co=cos(o);h2=cos((i+o)*.5)**2;ch=cos((i-o)*.5)
    v=exterior(i,o,0.)
    clear=fresnel(ch,COAT[0])*micro(ci,co,h2,COAT[1],True)
    expect=np.stack([(target(v,d)+clear)*ci for d in DYE],-1)
    q=coefficients(cyc,abs(o))
    sub=np.array([approx(prepare(cc,abs(sn),np.array([xi]),np.array([0.]),np.array([cz])),row)[0]
       for cc,sn,xi,cz,row in zip(co,sin(o),np.where(o<0,-1.,1.)*sin(i),ci,q)])
    return expect,sub+ci*clear,ci,clear
def expose(sun):
    diffuse=sun=='sky'
    bk.inputs[1].default_value=float(diffuse)
    light.energy=float(not diffuse)
    lamp.rotation_euler=(0,0 if diffuse else np.radians(sun),0)
    sc.cycles.samples=(int(os.environ.get('SKY','48')) if diffuse else int(os.environ.get('N','4')))
    fn=outdir/(tag+'-'+str(sun)+'.exr')
    sc.render.filepath=str(fn)
    bpy.ops.render.render(write_still=True)
    rgb=OpenEXR.File(str(fn)).channels()['RGB'].pixels[:,:,:3]
    px=rgb.reshape(w,n,w,3)[:,:,w//4:-w//4,:].mean((0,2))
    print('DATA',sun,px[n//2],px.min(),px.max(),flush=True)
    if diffuse:
        np.savetxt(outdir/(tag+'-sky.csv'),np.c_[angles,px],delimiter=',',header='tile tilt,red,green,blue')
        return px
    ok=(np.abs(sun-angles)<88.)
    t,mu,ci,clr=simulate(angles[ok],sun)
    r=px[ok];g=r[:,1]
    e=abs(r-t)/np.maximum(.001,t)
    l=abs(g-mu)/np.maximum(.001,mu)
    m=abs(2*angles[ok]-sun)
    lo=m>=2.
    print('DATA expected',np.round(t[t[:,1].argmax()],6),'error median P90 max',np.quantile(e,[.5,.9,1]).round(6),'green CYCLES vs projected',np.quantile(l,[.5,.9,1]).round(6),'noncoat P90',round(np.quantile(l[lo],.90),6),flush=True)
    np.savetxt(outdir/(tag+'-'+str(sun)+'.csv'),np.c_[angles[ok],ci,t,r,mu],delimiter=',',header='tile tilt,cos i,model R,model G,model B,Cycles R,Cycles G,Cycles B,projected G')
    return px
if __name__=='__main__':
    for j in sys.argv[1:] or ['0','45','84','108','136','158','sky']:
        expose(float(j) if j!='sky' else 'sky')
