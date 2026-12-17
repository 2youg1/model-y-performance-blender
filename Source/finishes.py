"""Surface library for the Y. Scene-linear colours, real-scale procedural textures."""
from form import *

def rgba(col):
    if np.isscalar(col):col=(col,)*3
    return (*col[:3],1.0)
class Nodes:
    def __init__(self,tree):
        self.t=tree
    def node(self,kind,x,y,label='',width=None,**props):
        node=self.t.nodes.new('ShaderNode'+kind if kind not in ('NodeGroupInput','NodeGroupOutput','NodeFrame') else kind)
        node.location=(x,y)
        if label:node.label=label;node.name=label
        if width:node.width=width
        for k,v in props.items():setattr(node,k,v)
        return node
    def link(self,a,b):
        self.t.links.new(a,b)
    def put(self,n,idx,value):
        if isinstance(value,bpy.types.NodeSocket):self.link(value,n.inputs[idx])
        else:n.inputs[idx].default_value=value
        return n
    def math(self,op,a,b,x,y,label=''):
        z=self.node('Math',x,y,label,operation=op)
        self.put(z,0,a);self.put(z,1,b)
        return z.outputs[0]
    def ramp(self,i,vals,x,y,label='',interp='EASE'):
        r=self.node('ValToRGB',x,y,label)
        self.put(r,0,i)
        r.color_ramp.interpolation=interp
        for k,(p,c) in enumerate(vals):
            e=r.color_ramp.elements[k] if k<2 else r.color_ramp.elements.new(p)
            e.position=p;e.color=rgba(c)
        return r.outputs[0]
    def mix(self,f,a,b,x,y,label='',mode='MIX'):
        s=self.node('MixRGB',x,y,label,blend_type=mode)
        self.put(s,0,f);self.put(s,1,a);self.put(s,2,b)
        return s.outputs[0]
    def noise(self,vec,scale,x,y,label='',detail=2,rough=.5):
        s=self.node('TexNoise',x,y,label);self.put(s,'Vector',vec);self.put(s,'Scale',scale)
        s.inputs['Detail'].default_value=detail;s.inputs['Roughness'].default_value=rough
        return s.outputs['Fac']
    def bump(self,i,strength,dist,x,y,label='',normal=None):
        n=self.node('Bump',x,y,label);self.put(n,'Height',i);self.put(n,'Strength',strength)
        self.put(n,'Distance',dist)
        if normal is not None:self.put(n,'Normal',normal)
        return n.outputs[0]
def new(key,name,col,metal=0,rough=.4):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgba(col);m.metallic=metal;m.roughness=rough
    m.node_tree.nodes.clear()
    G.mat[key]=m
    n=Nodes(m.node_tree);out=n.node('OutputMaterial',520,160,'Surface')
    return m,n,out
def pbr(key,name,col,metal=0,rough=.4,coat=0,cr=.11,spec=.5,texture=None,sheen=0,aniso=0,ior=1.5,emission=0):
    m,n,out=new(key,name,col,metal,rough)
    p=n.node('BsdfPrincipled',160,160,name,270)
    for k,v in [('Base Color',rgba(col)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',cr),('Specular IOR Level',spec),('Sheen Weight',sheen),('Anisotropic',aniso),('IOR',ior)]:
        if k in p.inputs:n.put(p,k,v)
    if emission:
        n.put(p,'Emission Color',rgba(col)); n.put(p,'Emission Strength',emission)
    if texture:
        scale,strength,height=texture
        uv=n.node('TexCoord',-680,10,'Metric coordinates')
        noise=n.noise(uv.outputs['Object'],scale,-430,10,'Surface grain',2.0,.52)
        n.put(p,'Normal',n.bump(noise,strength,height,-130,10,'Microstructure'))
    n.link(p.outputs[0],out.inputs[0])
    return m,n,p,out
def glass(key,name,col,shadow,rough=.013,ior=1.51):
    m,n,out=new(key,name,col,0,rough);m.diffuse_color=(*[.038,.054,.067],.65)
    m.surface_render_method='DITHERED'
    p=n.node('BsdfGlass',-410,320,'Laminated glass',200);n.put(p,'Color',rgba(col));n.put(p,'Roughness',rough);n.put(p,'IOR',ior)
    t=n.node('BsdfTransparent',-400,60,'Transmitted daylight');n.put(t,0,rgba(shadow))
    d=n.node('LightPath',-690,570,'Shadow rays');a=n.node('MixShader',70,360,'Direct light pass')
    n.put(a,0,d.outputs['Is Shadow Ray']);n.put(a,1,p.outputs[0]);n.put(a,2,t.outputs[0]);n.link(a.outputs[0],out.inputs[0])
    return m
def lum(key,name,col,power):
    m,n,out=new(key,name,col)
    s=n.node('Emission',120,130,'Emitter  ·  '+name,230);n.put(s,0,rgba(col));n.put(s,1,power)
    n.put(out,0,s.outputs[0]);return m
def setup():
    from coating import quicksilver
    quicksilver()
    pbr('gap','04   /   Panel return',.0028,0,.54,spec=.17)
    pbr('seal','04   /   EPDM seal',.009,0,.47,spec=.35,texture=(1650,.2,.00004))
    pbr('liner','04   /   Fender felt',.008,0,.76,spec=.19,texture=(720,.43,.00036),sheen=.05)
    pbr('skirt','04   /   Grained anthracite',(.020,.023,.028),.05,.39,texture=(1920,.21,.00008))
    pbr('satin','04   /   Satin basalt',(.022,.025,.030),.32,.28,.23,.21)
    pbr('trim','04   /   Obsidian gloss',(.005,.006,.008),.16,.137,.58,.071)
    pbr('rim','05   /   Arachnid   •   Graphite forged',(.086,.089,.096),.856,.288,.49,.141,texture=(5630,.105,.000017))
    pbr('blade','05   /   Aero insert   •   Matte',(.0126,.0133,.0157),.376,.386,.12)
    pbr('barrel','05   /   Powder coat',.034,.70,.36)
    pbr('bright','05   /   Turned aluminium',(.44,.46,.48),.94,.19)
    pbr('darksteel','05   /   Gunmetal',(.067,.072,.081),.877,.256)
    pbr('chrome','05   /   Bright chrome',(.69,.719,.74),1.,.105)
    pbr('mirror','05   /   Electrochromic silver',(.77,.826,.853),1.,.018)
    pbr('rotor','05   /   Cast iron friction track',(.198,.189,.177),.86,.38,texture=(3300,.065,.000024),aniso=.39)
    pbr('tyre','05   /   Tyre compound',(.016,.0165,.0176),0,.507,spec=.403,texture=(2920,.29,.000088))
    pbr('velvet','05   /   Textured relief',(.0043,.0044,.0047),0,.623,spec=.128,texture=(3840,.21,.00004))
    pbr('tread','05   /   Tread surface',(.021,.0216,.0226),0,.554,spec=.319,texture=(1820,.321,.000113))
    pbr('letter','05   /   Raised rubber',(.024,.025,.027),0,.466,spec=.417,texture=(1500,.21,.000058))
    pbr('red','05   /   Performance red',(.55,.013,.009),.26,.245,.79,.085)
    pbr('letterwhite','05   /   Pad print',.78,0,.39)
    import fenestration
    fenestration.setup()
    glass('optic','06   /   Optical PMMA',(.975,.991,.999),.975,.015,1.49)
    glass('smoke','06   /   Smoke acrylic',(.591,.622,.677),.73,.024,1.49)
    pbr('glossband','02   /   Satin black anodising',(.013,.0135,.015),.43,.254,.22,.188)
    pbr('blackglass','02   /   Black glass',(.0028,.0031,.0038),.02,.088,.27,.035)
    pbr('conductor','02   /   Copper frit',(.125,.066,.034),.53,.286)
    pbr('frit','02   /   Ceramic border',(.004,.005,.007),.08,.09,.35,.048)
    pbr('lens','06   /   Camera optics',(.008,.019,.034),.46,.088,1.0,.033)
    pbr('tail','06   /   Garnet',(.243,.003,.005),.33,.18,.93,.082)
    pbr('reflect','06   /   Prismatic ruby',(.37,.005,.002),.59,.255,.81,.106,texture=(510,.48,.00058))
    pbr('clear','06   /   Diffusion lens',(.55,.603,.66),.38,.24,.88,.13)
    lum('drl','06   /   Daylight blades',(.869,.934,1.),5.8)
    lum('run','06   /   Indirect light bar',(1.,.0035,.0014),4.55)
    lum('amb','07   /   Ice ambient',(.237,.587,1.),1.96)
    lum('led','07   /   HMI backlight',(.72,.83,1.),.8)
    import hide
    hide.setup()
    pbr('pipe','07   /   Dove grey   •   Piping',(.346,.358,.366),0,.49,texture=(1800,.17,.000036))
    pbr('stitch','07   /   Pearl   •   Thread',(.645,.654,.669),0,.56,sheen=.14)
    pbr('oled','07   /   Display glass',(.0045,.006,.009),.25,.134,.78,.07)
    import weave
    weave.setup()
