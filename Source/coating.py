"""Automotive finish. All microstructure is carried by the mesh in metres.
Analytic construction and validation of the angular kernel are in Optics/.
The only shader direction is the current path direction in the shading frame.
"""
from form import *
import skin
from finishes import Nodes,rgba,new

IOR=1.51
# GGX slope scale, checked against the transverse spread of two reflected verticals.
ALPHA=.0022

def atlas():
    p = np.load(D/'Optics'/'coefficients.npy', allow_pickle=False)
    h,w,k=p.shape
    a=bpy.data.images.new('QS    /    Angular scattering   •   RGB Φ',w,h,alpha=True,float_buffer=True)
    a.colorspace_settings.name='Non-Color'
    a.alpha_mode='CHANNEL_PACKED'
    q=np.ones((h,w,4),np.float32)
    q[...,:3]=p
    a.pixels.foreach_set(q.ravel())
    a.update()
    a.pack()
    a['Domain']='0 – 90 degrees. First half plus one RGB throughput, remaining rows microfacet kernel parameters.'
    return a

def io(g,name,kind='Float',out=False,val=None,low=0,high=1,tip=''):
    p=g.interface.new_socket(name=name,in_out='OUTPUT' if out else 'INPUT',socket_type='NodeSocket'+kind)
    if kind=='Float':p.min_value=low;p.max_value=high
    if val is not None:p.default_value=val
    if tip:p.description=tip
    return p

class Graph(Nodes):
    def vec(self,op,a,b,x,y,label=''):
        q=self.node('VectorMath',x,y,label,operation=op)
        self.put(q,0,a)
        if b is not None:self.put(q,'Scale' if op=='SCALE' else 1,b)
        return q.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
    def norm(self,a,x,y,label=''):
        return self.vec('NORMALIZE',a,None,x,y,label)
    def add(self,a,b,x,y,label=''):
        z=self.node('AddShader',x,y,label)
        self.put(z,0,a);self.put(z,1,b)
        return z.outputs[0]
    def sub(self,g,x,y,label,width=235,col=(.13,.28,.33)):
        node=self.node('Group',x,y,label,width)
        node.node_tree=g
        node.use_custom_color=True
        node.color=col
        return node

def flake_kernel():
    # Isotropic statistical sample. Two independent uniform random vectors give
    # a triangular deviate of zero mean and variance 1/6 on each axis. Projection
    # to the tangent plane leaves that variance unchanged in both tangent axes.
    g=bpy.data.node_groups.new('QS    /    01   Platelet slope field','ShaderNodeTree')
    io(g,'Cell pitch · µm',val=18.,low=8,high=60)
    io(g,'Slope','Vector',out=True)
    n=Graph(g)
    s=n.node('NodeGroupInput',-1520,240)
    pos=n.node('TexCoord',-1510,-35,'Metres  /  bound to the part')
    scale=n.math('DIVIDE',1000000.,s.outputs[0],-1270,310,'Per metre')
    uv=n.vec('SCALE',pos.outputs['Object'],scale,-1050,140,'Metric cells')
    dust=n.node('TexVoronoi',-830,100,'Platelet centres',180,feature='F1',distance='EUCLIDEAN')
    n.put(dust,'Vector',uv);n.put(dust,'Scale',1.)
    n.put(dust,'Detail',0.)
    rng=n.node('TexWhiteNoise',-596,-160,'Second moment')
    n.put(rng,'Vector',dust.outputs['Position'])
    v=n.vec('ADD',dust.outputs['Color'],rng.outputs['Color'],-382,50,'Slope population')
    v=n.vec('SUBTRACT',v,(1.,1.,1.),-170,70,'Centre on zero')
    rot=n.node('VectorTransform',38,40,'Follow the body',vector_type='VECTOR',convert_from='OBJECT',convert_to='WORLD')
    n.put(rot,'Vector',v)
    normal=n.node('NewGeometry',60,-330,'Surface')
    proj=n.vec('PROJECT',rot.outputs[0],normal.outputs[0],260,-120,'Normal component')
    tangent=n.vec('SUBTRACT',rot.outputs[0],proj,480,45,'Tangent-plane slope')
    # Slope SD = 0.63·alpha/sqrt(2). The local Beckmann retains the remaining variance.
    delta=n.vec('SCALE',tangent,math.sqrt(3)*.63,710,70,'Resolved part of variance')
    n.put(n.node('NodeGroupOutput',950,140),0,delta)
    return g

def metric_fields():
    import skin
    ims=[]
    for j,tag in enumerate(skin.NAMES):
        p=skin.texture(j)
        h,w,k=p.shape
        a=bpy.data.images.new('QS    /    '+tag,w,h,alpha=True,float_buffer=True)
        a.colorspace_settings.name='Non-Color';a.alpha_mode='CHANNEL_PACKED'
        q=np.ones((h,w,4),np.float32)
        q[...,:3]=p
        a.pixels.foreach_set(q.ravel());a.update();a.pack()
        a['Tile width (mm)']=skin.BANDS[j][0]
        a['Surface']='R, G store height derivatives in mrad. B stores height in µm. Synthetic Fourier surface.'
        ims.append(a)
    return ims

def field_frame(ims):
    import skin
    g=bpy.data.node_groups.new('QS    /    06   Directional texture sampling','ShaderNodeTree')
    for k in ('Surface location','Part normal','Rotation','Origin','Band gains'):io(g,k,'Vector')
    io(g,'Weighted slope','Vector',out=True)
    io(g,'Variance',out=True)
    n=Graph(g);s=n.node('NodeGroupInput',-1470,337,'Surface coordinates',207).outputs
    def rotate(v,x,y,invert=False):
        a=n.node('VectorRotate',x,y,'Surface frame' if not invert else 'To part frame',rotation_type='EULER_XYZ',invert=invert)
        n.put(a,0,v);n.put(a,'Rotation',s[2])
        return a.outputs[0]
    plane=rotate(s[0],-1195,498)
    ori=rotate(s[1],-1197,-374)
    sep=n.node('SeparateXYZ',-951,-533,'Angle weight');n.put(sep,0,ori)
    power=n.math('MULTIPLY',sep.outputs[2],sep.outputs[2],-693,-569,'Cosine squared')
    w=n.math('MULTIPLY',power,power,-453,-582,'Projection')
    var=n.math('MULTIPLY',w,w,295,-603,'Variance')
    gain=n.node('SeparateXYZ',-685,840,'Spatial spectrum');n.put(gain,0,s[4])
    bands=[]
    for j,im in enumerate(ims):
        y=590-j*352
        uv=n.vec('SCALE',plane,1000.*skin.PITCH/skin.BANDS[j][0],-940,y,'Metric tile')
        uv=n.vec('ADD',uv,s[3],-677,y,'Offset')
        tex=n.node('TexImage',-440,y,skin.NAMES[j],225,image=im,extension='REPEAT',interpolation='Linear')
        n.put(tex,'Vector',uv)
        s1=n.vec('SCALE',tex.outputs['Color'],gain.outputs[j],-139,y,'Amplitude')
        bands.append(s1)
    t=n.vec('ADD',bands[0],bands[1],117,399,'Long and medium')
    t=n.vec('ADD',t,bands[2],324,235,'Fine')
    delta=n.vec('MULTIPLY',t,(1.,1.,0.),540,237,'In-plane slope')
    delta=n.vec('SCALE',delta,w,764,227,'Projection weight')
    m=rotate(delta,994,257,True)
    out=n.node('NodeGroupOutput',1265,217)
    n.put(out,0,m);n.put(out,1,var)
    return g

def film_normal():
    import skin
    g=bpy.data.node_groups.new('QS    /    07   Clear-film relief   •   measured scale','ShaderNodeTree')
    io(g,'Waviness · µm',val=skin.band_rms(),low=0.,high=3.5)
    for tag in ['Long waves','Short waves','Fine peel']:io(g,tag,val=1.,low=0,high=3.)
    io(g,'Normal','Vector',out=True)
    n=Graph(g)
    s=n.node('NodeGroupInput',-1775,737,'Film properties',186).outputs
    strength=n.math('MULTIPLY',s[0],.001*skin.PITCH/skin.band_rms(),-1472,882,'µm per mm to slope')
    gain=n.node('CombineXYZ',-1499,486,'Band gains');[n.put(gain,i,s[i+1]) for i in range(3)]
    pos=n.node('TexCoord',-1695,102,'Part coordinates')
    geo=n.node('NewGeometry',-1667,-255,'Shading normal')
    local=n.node('VectorTransform',-1370,-129,'To part frame',vector_type='NORMAL',convert_from='WORLD',convert_to='OBJECT')
    n.put(local,0,geo.outputs['Normal'])
    group=field_frame(metric_fields())
    q=[];v=[]
    for i,(mat,offs) in enumerate(skin.PROJECTIONS):
        a=n.sub(group,-1061,1110-421*i,'Direction   %02d'%(i+1),216)
        for j,z in enumerate([pos.outputs['Object'],local.outputs[0],skin.Rotation.from_matrix(mat).as_euler('xyz'),offs,gain.outputs[0]]):
            n.put(a,j,z)
        q.append(a.outputs[0]);v.append(a.outputs[1])
    def reduce(items,vec,col,y):
        a=items;level=0
        while len(a)>1:
            b=[]
            for i in range(0,len(a),2):
                if i+1==len(a):b.append(a[i]);continue
                dy=y-(1<<level)*424*(.74+i)
                x=col+level*215
                u=(n.vec if vec else n.math)('ADD',a[i],a[i+1],x,dy,'Sum')
                u.node.hide=True;b.append(u)
            level+=1;a=b
        return a[0]
    delta=reduce(q,True,-719,1300)
    weight=reduce(v,False,-717,1039)
    norm=n.math('SQRT',weight,0.,-10,-544,'RMS normalisation')
    amp=n.math('DIVIDE',strength,norm,222,-235,'Slope amplitude')
    ds=n.vec('SCALE',delta,amp,429,128,'Local height derivative')
    proj=n.vec('PROJECT',ds,local.outputs[0],642,-78,'Normal component')
    grad=n.vec('SUBTRACT',ds,proj,849,40,'Surface gradient')
    h=n.vec('SUBTRACT',local.outputs[0],grad,1075,110,'Perturbed normal')
    globaln=n.node('VectorTransform',1310,81,'To world frame',vector_type='NORMAL',convert_from='OBJECT',convert_to='WORLD')
    n.put(globaln,0,h)
    n.put(n.node('NodeGroupOutput',1559,177),0,n.norm(globaln.outputs[0],1328,-246))
    return g


def clear_kernel():
    g=bpy.data.node_groups.new('QS    /    02   Clear film   •   air–resin interface','ShaderNodeTree')
    io(g,'Index of refraction',val=IOR,low=1.43,high=1.58)
    io(g,'RMS scale',val=math.sqrt(ALPHA),low=.027,high=.21)
    io(g,'Waviness · µm',val=skin.band_rms(),low=0.,high=3.5)
    for tag in ['Long waves','Short waves','Fine peel']:io(g,tag,val=1.,low=0,high=3.)
    io(g,'Finish','Shader',out=True)
    n=Graph(g);s=n.node('NodeGroupInput',-1250,555,'Resin').outputs
    field=n.sub(film_normal(),-538,166,'Measured-scale height field',244)
    for k in range(4):n.put(field,k,s[k+2])
    normal=field.outputs[0]
    p=n.node('BsdfPrincipled',53,560,'Fresnel   /   GGX dielectric',255,distribution='GGX')
    for k,v in [('Base Color',(0.,0.,0.,1.)),('IOR',1.),('Specular IOR Level',0.),('Coat Weight',1.),
                ('Coat IOR',s[0]),('Coat Roughness',s[1]),('Coat Normal',normal)]:n.put(p,k,v)
    n.put(n.node('NodeGroupOutput',440,430),0,p.outputs[0])
    return g

def lobe_kernel(resolved=False):
    g=bpy.data.node_groups.new('QS    /    03   Apparent slopes'+('   ·   sampled' if resolved else ''),'ShaderNodeTree')
    for name,kind in [('Energy','Color'),('Shape','Vector'),('Tangent','Vector'),('Normal','Vector')]:io(g,name,kind)
    if resolved:
        io(g,'Local deviation','Vector')
        io(g,'Sample fraction',val=.19,low=0,high=.75)
    io(g,'Reflected','Shader',out=True)
    n=Graph(g);s=n.node('NodeGroupInput',-1030,300).outputs
    dec=n.node('SeparateXYZ',-810,186,'Roughness   /   tilt   /   stretch')
    n.put(dec,0,s[1])
    shift=n.vec('SCALE',s[2],dec.outputs[1],-595,81,'Tangent displacement')
    u=n.vec('ADD',s[3],shift,-386,88,'Lobe centre')
    N=n.norm(u,-176,80,'Corrected normal')
    def beck(N,r,x,y,tag):
        g=n.node('BsdfAnisotropic',x,y,tag,202,distribution='BECKMANN')
        for k,v in [('Color',s[0]),('Roughness',r),('Anisotropy',dec.outputs[2]),('Tangent',s[2]),('Normal',N)]:n.put(g,k,v)
        return g.outputs[0]
    bsdf=beck(N,dec.outputs[0],372,370,'Integrated scattering')
    if resolved:
        r=dec.outputs[0];alpha=n.math('MULTIPLY',r,r,-569,-271,'RMS slope')
        delta=n.vec('SCALE',s[4],alpha,-352,-255,'Local platelet')
        nu=n.norm(n.vec('ADD',delta,N,-110,-181,'Mean orientation'),97,-202,'Local normal')
        r1=n.math('MULTIPLY',r,(1-.63**2)**.25,71,-402,'Residual width')
        glint=beck(nu,r1,372,-80,'Discrete scattering')
        v=n.node('MixShader',699,208,'Partition energy')
        n.put(v,0,s[5]);n.put(v,1,bsdf);n.put(v,2,glint)
        bsdf=v.outputs[0]
    n.put(n.node('NodeGroupOutput',983,307),0,bsdf)
    return g

def transmitted_diffuse():
    # Basis integration, no artistic contour threshold. In Cycles the diffuse
    # cone closure evaluates a linearly declining radiance / cosine product
    # on an angular interval with pdf 1/[2 pi (1-cos b)]. Combine positive
    # intervals to approximate the Fresnel-attenuated Lambert return.
    g=bpy.data.node_groups.new('QS    /    05   Entry transmission   •   solid angle','ShaderNodeTree')
    io(g,'Integrated colour','Color')
    io(g,'Scattered','Shader',out=True)
    n=Graph(g)
    s=n.node('NodeGroupInput',-890,170).outputs[0]
    edge=np.radians([0.,14.,29.,46.,61.,72.,79.,83.,86.,88.,90.])
    c=np.cos(edge)
    q=np.sqrt(IOR*IOR-1+c*c)
    fres=.5*(((c-q)/(c+q))**2+((IOR*IOR*c-q)/(IOR*IOR*c+q))**2)
    ret=c*(1.-fres)/(1.-fres[0])*np.exp(-.276*(IOR/q-1.))
    gain=2*(1.-c[1:])*(-np.diff(ret))
    vals=[]
    for j,(a,b,r) in enumerate(zip(edge[:-1],edge[1:],gain)):
        y=1070-j*223
        tag='%.0f° – %.0f°'%tuple(np.degrees([a,b]))
        f=n.vec('SCALE',s,float(r),-554,y,'Solid angle   '+tag);f.node.hide=True
        c=n.node('BsdfToon',-273,y,'Transmission   '+tag,185,component='DIFFUSE')
        n.put(c,'Size',a*2./pi);n.put(c,'Smooth',(b-a)*2./pi);n.put(c,'Color',f)
        vals.append((c.outputs[0],y))
    x=10
    while len(vals)>1:
        nextvals=[]
        for i in range(0,len(vals),2):
            if i+1>=len(vals):nextvals.append(vals[i]);continue
            y=(vals[i][1]+vals[i+1][1])/2
            nextvals.append((n.add(vals[i][0],vals[i+1][0],x,y),y))
        vals=nextvals;x+=208
    n.put(n.node('NodeGroupOutput',x,vals[0][1]),0,vals[0][0])
    return g

def buried_kernel(data):
    g=bpy.data.node_groups.new('QS    /    04   Buried reflection   •   refracted lobes','ShaderNodeTree')
    io(g,'Filter','Color',val=(1.,1.,1.,1.))
    io(g,'Cell pitch · µm',val=18.,low=8,high=60)
    io(g,'Sample fraction',val=.19,low=0,high=.75)
    io(g,'Return','Shader',out=True)
    n=Graph(g)
    s=n.node('NodeGroupInput',-1730,1160,'Film microstructure',215).outputs
    geo=n.node('NewGeometry',-1750,643,'Ray direction and shading frame',218)
    N=geo.outputs['Normal'];I=geo.outputs['Incoming']
    proj=n.vec('PROJECT',I,N,-1478,661,'Axial component')
    t=n.vec('SUBTRACT',I,proj,-1260,655,'Plane of incidence')
    t=n.norm(t,-1035,650,'Local meridian')
    cos0=n.vec('DOT_PRODUCT',N,I,-1491,140,'Cosine to exit ray')
    clamp=n.node('Clamp',-1280,130,'Front hemisphere')
    n.put(clamp,0,cos0)
    theta=n.math('ARCCOSINE',clamp.outputs[0],0.,-1060,110,'Angle in air')
    w,h=data.size
    tx=n.math('MULTIPLY_ADD',theta,(w-1)*2./(pi*w),-822,100,'Angular coordinate')
    tx.node.inputs[2].default_value=.5/w
    sample=n.sub(flake_kernel(),-676,1230,'Platelet microstructure')
    n.put(sample,0,s[1])
    classic=lobe_kernel(False)
    micro=lobe_kernel(True)
    def fetch(row,x,y,label):
        uv=n.node('CombineXYZ',x,y,'Row %.0f'%row)
        n.put(uv,0,tx);n.put(uv,1,(row+.5)/h)
        im=n.node('TexImage',x+213,y,label,216,image=data,extension='EXTEND',interpolation='Linear')
        n.put(im,0,uv.outputs[0]);im.hide=True
        return im.outputs['Color']
    def coeff(index,y):
        data=fetch(index,-365,y,'RGB return   ·   %d'%index)
        f=n.mix(1.,data,s[0],125,y,'Filter','MULTIPLY')
        f.node.hide=True
        return f
    q=[]
    number=(h-1)//2
    for i in range(number):
        y=881-i*494
        color=coeff(i+1,y)
        vec=fetch(i+number+1,-365,y-198,'Slope parameters   ·   %d'%(i+1))
        l=n.sub(micro if not i else classic,462,y,'Kernel   %02d   /   %s'%(i+1,['Fine structure','Platelets','Shoulder','Wide scatter','Dispersed','Tail'][i]),246)
        for k,a in enumerate([color,vec,t,N]):n.put(l,k,a)
        if not i:n.put(l,4,sample.outputs[0]);n.put(l,5,s[2])
        q.append(l.outputs[0])
    y=881-number*494
    kd=n.sub(transmitted_diffuse(),457,y,'Multiple and edge scattering',239)
    n.put(kd,0,coeff(0,y))
    a=q+[kd.outputs[0]]
    lev=1
    while len(a)>1:
        b=[]
        for i in range(0,len(a),2):
            if i+1==len(a):b.append(a[i])
            else:b.append(n.add(a[i],a[i+1],555+260*lev,992-494*(i+.69)*(2**(lev-1)),'Scattered flux'))
        lev+=1;a=b
    n.put(n.node('NodeGroupOutput',600+260*lev,0),0,a[0])
    return g

def quicksilver():
    m,main,out=new('qs','01   /   Quicksilver   •   Layered metallic',(.347,.359,.371),.76,.27)
    a=atlas()
    g=bpy.data.node_groups.new('QS    /    Quicksilver   •   stratified metallic','ShaderNodeTree')
    io(g,'Clear IOR',val=IOR,low=1.43,high=1.58,tip='Air / resin interface only. The buried response was calculated at n = 1.51.')
    io(g,'Clear roughness',val=math.sqrt(ALPHA),low=.027,high=.21,tip='Perceptual roughness. The GGX alpha is its square.')
    io(g,'Waviness · µm',val=skin.band_rms(),low=0.,high=3.5,tip='Nominal RMS relief at unit band gains. Zero gives a level film.')
    io(g,'Platelet pitch · µm',val=18.,low=8,high=60,tip='Characteristic spacing of the resolved platelet population in object space.')
    io(g,'Sample fraction',val=.19,low=0.,high=.75,tip='Share of the first kernel resolved into platelet normals. Zero uses the full integrated distribution.')
    io(g,'Additional filter','Color',val=(1.,1.,1.,1.),tip='Optional multiplicative filter on the buried return, linear RGB. Leave white for the standard finish.')
    for tag,detail in zip(['Long waves','Short waves','Fine peel'],['3 to 30 mm','0.3 to 3 mm','0.1 to 0.3 mm']):
        io(g,tag,val=1.,low=0,high=3.,tip='Relative amplitude, wavelengths '+detail)
    io(g,'Finish','Shader',out=True)
    n=Graph(g)
    s=n.node('NodeGroupInput',-539,283,'Film properties',222).outputs
    top=n.sub(clear_kernel(),-157,412,'Clear   /   dielectric',247,(.19,.245,.35))
    base=n.sub(buried_kernel(a),-155,86,'Base   /   aluminium in resin',247,(.21,.288,.291))
    for i in range(3):
        n.put(top,i,s[i]);n.put(top,i+3,s[i+6]);n.put(base,i,s[[5,3,4][i]])
    v=n.add(top.outputs[0],base.outputs[0],197,306,'Attenuated layers')
    n.put(n.node('NodeGroupOutput',452,329),0,v)
    u=main.node('Group',-156,249,'QUICKSILVER   /   Film controls',338);u.node_tree=g
    u.use_custom_color=True;u.color=(.16,.25,.31)
    main.link(u.outputs[0],out.inputs[0]);out.location=(300,249)
    m['Notes']='Dielectric clear + attenuated scatter in the local ray frame. No camera coordinates, lighting presets, emission or photo textures.'
    m['Profile']='QS 1.51  |  optical depth 0.292 / 0.276 / 0.269  |  studio approximation using generic silver-paint data'
    return m
