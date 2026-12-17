"""Solar glazing. Solid dielectric with attenuation in actual optical path length.
The separate shadow branch represents a plane parallel plate, including internal
reflections. The direct-light integrator in Cycles cannot sample a refractive
caustic between an area emitter and a diffuse seat at ordinary sample counts.
Units at the shader boundary are metres. Inputs are artistic, not Tesla spectra.
"""
from finishes import *
# Normal transmission includes the two surface Fresnel terms. R, G, B bands.
# Thicknesses include the lamination and are modelled between offset faces.
WINDOWS=[
    ('wind','Windshield   •   solar control',4.90,(.753,.801,.797)),
    ('glass','Front   •   acoustic',4.45,(.691,.753,.750)),
    ('tint','Rear   •   privacy',4.15,(.194,.218,.227)),
    ('hatch','Heated backlight',4.10,(.188,.207,.212)),
    ('roof','IR coated   •   canopy',4.30,(.042,.053,.064))]
IOR=1.52
def extinction(rgb,d,eta=IOR):
    # Invert T = (1-F)^2 A / (1 - F^2 A^2)
    f=((eta-1)/(eta+1))**2
    t=A(rgb)
    a=2*t/((1-f)**2+sqrt((1-f)**4+4*t*t*f*f))
    return -np.log(a)*1000/d
def plate(t,cos_air,eta=IOR):
    c=np.clip(A(cos_air),0.,1.)
    g=sqrt(1-(1-c*c)/(eta*eta))
    r=.5*((eta*c-g)/(eta*c+g))**2+.5*((c-eta*g)/(c+eta*g))**2
    a=exp(-A(t)/g[...,None])
    f=r[...,None];trans=(1-f)**2*a/(1-f*f*a*a)
    return trans,f+f*a*trans
def group():
    tree=bpy.data.node_groups.new('GLASS    /    Solid dielectric    •    Beer–Lambert','ShaderNodeTree')
    n=Nodes(tree)
    for key,t,d,lo,hi in [('Absorption / m','Vector',(34.,29.,30.),0,2000),('Thickness mm','Float',4.,.2,20.),
        ('IOR','Float',IOR,1.01,2.2),('Polish','Float',.0095,.0,.25)]:
        a=tree.interface.new_socket(name=key,in_out='INPUT',socket_type='NodeSocket'+t)
        a.default_value=d;a.min_value=lo;a.max_value=hi
    tree.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
    i=n.node('NodeGroupInput',-2040,180,'Optical data',185)
    o=n.node('NodeGroupOutput',1400,310,'Transport')
    g=n.node('NewGeometry',-2030,790,'Interface side')
    path=n.node('LightPath',-1775,1065,'Path segment')
    def vm(op,a,b,x,y,label):
        node=n.node('VectorMath',x,y,label,170,operation=op)
        n.put(node,0,a);n.put(node,3 if op=='SCALE' else 1,b)
        return node.outputs[1 if op=='DOT_PRODUCT' else 0]
    # For all camera, reflected and refracted paths the end of each interior
    # segment, including a total internal reflection, owns that segment's loss.
    length=n.math('MULTIPLY',path.outputs['Ray Length'],g.outputs['Backfacing'],-1495,912,'Interior distance   /   m')
    tau=vm('SCALE',i.outputs[0],length,-1200,915,'Optical depth')
    def att(v,x,y):
        a=n.node('VectorMath',x,y,'exp (−τ)',185,operation='POWER')
        n.put(a,0,(math.exp(-1.),)*3);n.put(a,1,v);return a.outputs[0]
    absorb=att(tau,-935,915)
    bsdf=n.node('BsdfGlass',207,905,'Interface   •   eta',215)
    n.put(bsdf,0,absorb);n.put(bsdf,'Roughness',i.outputs['Polish']);n.put(bsdf,'IOR',i.outputs['IOR'])
    # Angular Beer term: sin(theta_t) = sin(theta_i) / n. On a direct-light
    # shadow ray, two transparent hits together reproduce one slab.
    mu=vm('DOT_PRODUCT',g.outputs['Normal'],g.outputs['Incoming'],-1745,-400,'Incidence cosine')
    mu2=n.math('MULTIPLY',mu,mu,-1510,-400)
    s2=n.math('SUBTRACT',1.,mu2,-1315,-400)
    ri=n.math('DIVIDE',1.,i.outputs['IOR'],-1745,-139,'Inverse index')
    ri2=n.math('MULTIPLY',ri,ri,-1505,-177)
    u=n.math('MULTIPLY',s2,ri2,-1110,-398,'Snell')
    u=n.math('SUBTRACT',1.,u,-912,-398)
    u=n.math('SQRT',u,0,-710,-398,'Internal cosine')
    thick=n.math('MULTIPLY',i.outputs[1],.001,-934,-158,'mm → m')
    l=n.math('DIVIDE',thick,u,-506,-260,'Oblique thickness')
    op=vm('SCALE',i.outputs[0],l,-299,-260,'Oblique depth')
    a=att(op,-87,-260)
    # Fresnel node by convention inverts its IOR on back faces.
    idx=n.mix(g.outputs['Backfacing'],i.outputs['IOR'],ri,-1240,302,'Air on both sides')
    f=n.node('Fresnel',-973,307,'F  unpolarised');n.put(f,0,idx);f=f.outputs[0]
    ff=n.math('SUBTRACT',1.,f,-705,308)
    fa=vm('SCALE',a,f,125,124,'F × A')
    fa2=vm('MULTIPLY',fa,fa,333,123,'Internal round trip')
    denom=vm('SUBTRACT',(1.,1.,1.),fa2,547,122,'Series denominator')
    tr=vm('DIVIDE',a,denom,540,-198,'Optical series')
    rt=n.node('VectorMath',754,-197,'Two interfaces',170,operation='POWER')
    n.put(rt,0,tr);n.put(rt,1,(.5,)*3)
    t=vm('SCALE',rt.outputs[0],ff,748,159,'Shadow per face')
    trans=n.node('BsdfTransparent',967,156,'Direct illumination')
    n.put(trans,0,t)
    out=n.node('MixShader',1188,310,'Path selection')
    n.put(out,0,path.outputs['Is Shadow Ray']);n.put(out,1,bsdf.outputs[0]);n.put(out,2,trans.outputs[0])
    n.put(o,0,out.outputs[0])
    return tree
def setup():
    tree=group()
    for key,name,d,rgb in WINDOWS:
        m,n,out=new(key,'02   /   '+name,(.02,.03,.04),rough=.01)
        m.diffuse_color=(.045,.061,.073,.63 if d>4.4 else .88)
        m.surface_render_method='DITHERED'
        z=n.node('Group',-40,170,'Optical plate   •   %.2f mm'%d,315)
        z.node_tree=tree;n.put(z,0,extinction(rgb,d));n.put(z,1,d)
        m['Target RGB (normal)']=rgb;m['Thickness mm']=d
        n.put(out,0,z.outputs[0])
