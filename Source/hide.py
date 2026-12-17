"""PU upholstery, soft-touch TPO, hard plastic and a short-pile interior weave.

The three packed maps are derived from CC0 captures in Trim. Each channel stores
a normalised measurement (mean .5 and standard deviation .122). Relief, optical
properties and tint are independently adjustable in every material.
"""
from form import *
from finishes import pbr,rgba

def pattern(obj,q):
    """Arclength on the cover before it turns behind the bolster. Unit metres.
    The centre is the origin, so the two opposing cut lines remain registered.
    Suppress strain in the lengthwise direction around narrow seam troughs.
    """
    from scipy.ndimage import gaussian_filter1d
    n,m=q.shape[:2]
    mid=m//2
    a=mag(np.diff(q,axis=1))
    u=np.column_stack((np.zeros(n),np.cumsum(a,axis=1)))
    u-=u[:,mid,None]
    idx=np.argsort(abs(u),axis=1)[:,:min(17,m)]
    # Central meridian on the upholstery, not the long distorted edges of a sewn patch.
    r=q[np.arange(n)[:,None],idx,:].mean(1)
    v=np.r_[0.,np.cumsum(mag(np.diff(r,axis=0)))]
    v-=v[len(v)//2]
    d=mag(np.diff(q,axis=0));local=np.row_stack((np.zeros(m),np.cumsum(d,axis=0)))
    local-=local[n//2,None,:]
    # Blend towards a relaxed pattern near seams. Full integration on the
    # turned edges introduces excessive shear at the change in panel width.
    drift=local-v[:,None]
    v=v[:,None]+.11*gaussian_filter1d(np.clip(drift,-12.,12.),1.38,axis=0)
    c=P(u,v,0.)*.001
    a=obj.data.attributes.new('Cover chart','FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',np.ascontiguousarray(c,np.float32).ravel())
    return obj

def measured(name):
    label='Trim   /   '+name+'   •   HRC'
    im=bpy.data.images.get(label)
    if im is None:
        im=bpy.data.images.load(str(D/'Trim'/(name+'.png')))
        im.name=label;im.colorspace_settings.name='Non-Color';im.pack()
    return im

def facing(n,p,coords,c,normal):
    # Rounded cut wall. Physical pitch and projected open area are kept
    # independent from the textile grain. The holes are relief-shaded.
    a=n.node('Attribute',-1902,-460,'Cover chart',attribute_name='Cover chart')
    a_chart=a.outputs['Vector']
    # Cross-bias stagger. The warp is stretched slightly less than the
    # weft when pulled from the waist to the shoulder of the seat.
    def dot_chart(a,b,y,label):
        k=n.node('VectorMath',-1465,y,label,operation='DOT_PRODUCT')
        n.put(k,0,a_chart)
        n.put(k,1,(a/.00261,b/.00261,0.))
        return k.outputs[1]
    s=dot_chart(.706,.757,-455,'Warp     •    2.52 mm')
    t=dot_chart(.81,-.593,-709,'Weft     •    2.61 mm')
    size=n.node('CombineXYZ',-1139,-501,'Staggered pitch')
    n.put(size,0,s);n.put(size,1,t)
    r=n.node('VectorMath',-839,-517,'Repeat',operation='FRACTION');n.put(r,0,size.outputs[0])
    dist=n.node('VectorMath',-608,-505,'Punch radius',operation='DISTANCE')
    n.put(dist,0,r.outputs[0]);n.put(dist,1,(.5,.5,0.))
    k=dist.outputs[1]
    lift=n.ramp(k,[(.061,.018),(.097,.214),(.131,.801),(.185,.959),(.224,1.)],-391,-789,'Recess')
    shade=n.ramp(k,[(.081,.018),(.101,.087),(.123,.412),(.141,.776),(.154,.927),(.186,1.)],-385,-436,'Shadow and return')
    surface=n.mix(shade,rgba((.013,.014,.016)),c,8,365,'Punch   /   scattered light')
    normal=n.bump(lift,.691,.000368,18,-495,'Rolled edge',normal)
    n.put(p,'Coat Normal',normal)
    return surface,normal

def surface(key,name,col,grain,pitch,rms,rough,dr,dc,spec,sheen,film=0.,top=.37,punch=False,metal=0.):
    m,n,p,out=pbr(key,'07   /   '+name,col,metal,rough,film,top,spec,sheen=sheen,ior=1.485)
    p.location=(561,411);out.location=(938,374)
    uv=n.node('TexCoord',-1872,548,'Metric coordinates')
    s=n.node('VectorMath',-1642,554,'Repeat   /   %.1f mm'%pitch,operation='SCALE')
    n.put(s,0,uv.outputs['Object']);n.put(s,'Scale',1000./pitch)
    t=n.node('TexImage',-1394,552,'Emboss   /   reflectance   /   pigment',254,projection='BOX',projection_blend=.283)
    t.image=measured(grain);n.put(t,0,s.outputs[0])
    c=n.node('SeparateXYZ',-1057,554,'Surface channels');n.put(c,0,t.outputs[0])
    h,g,tone=c.outputs[:3]
    normal=n.bump(h,1.,rms*8.2258e-6,-678,-116,'Relief   /   %.1f µm RMS'%rms)
    # Lower-frequency gathering at light grazing angles. No photographic
    # shading is copied across from the source scan.
    uv2=n.noise(uv.outputs['Object'],47.7,-1395,799,'Millimetre tooth',2.,.498)
    w=n.math('MULTIPLY',uv2,.061,-1075,800)
    variation=n.math('MULTIPLY',g,dr*8.2258,-805,520,'Matte variation')
    variation=n.math('ADD',variation,rough-dr*4.1129-.0305,-592,529)
    n.put(p,'Roughness',n.math('ADD',variation,w,-384,550,'Local roughness'))
    tint=n.math('MULTIPLY',tone,dc*8.2258,-789,266)
    tint=n.math('ADD',tint,1.-dc*4.1129,-582,269)
    colour=n.node('VectorMath',-343,275,'Pigment',operation='SCALE')
    n.put(colour,0,col);n.put(colour,'Scale',tint)
    reflect=colour.outputs[0]
    if film:
        # Satin PU skin. The surface lacquer follows the grain instead of
        # reflecting as though it were a polished transparent sheet.
        n.put(p,'Coat IOR',1.474)
        n.put(p,'Coat Roughness',n.math('ADD',variation,top-rough+.031,-218,824,'PU finish'))
        n.put(p,'Coat Normal',normal)
    if punch:reflect,normal=facing(n,p,uv,reflect,normal)
    n.put(p,'Normal',normal);n.put(p,'Base Color',reflect)
    if 'Sheen Roughness' in p.inputs:n.put(p,'Sheen Roughness',.634)
    m['RMS height µm']=rms
    m['Period mm']=pitch
    m['Trim sample']=grain
    return m

def setup():
    for k,label in [('hide','Side bolster'),('ventX','Ventilated back'),('ventZ','Seat pan')]:
        surface(k,'Mist grey   •   '+label,(.515,.512,.491),'Emboss',204.8,16.7,.467,.046,.027,.262,.034,.225,.334,k!='hide')
    surface('coal','Anthracite hide',(.0157,.0164,.0183),'Emboss',174.,19.3,.439,.053,.094,.298,.017,.167,.332)
    surface('nappa','Satin PU   •   solid rim',(.0116,.0127,.0146),'Emboss',143.,16.4,.399,.057,.077,.268,.014,.144,.339)
    surface('shell','Satin shell   •   fine injection',(.0211,.0221,.025),'Stipple',121.5,9.4,.387,.032,.054,.39,.013,.043,.316)
    surface('dash','Instrument soft touch',(.014,.0153,.0172),'Stipple',197.,18.9,.498,.059,.082,.324,.011)
    surface('twill','Headlining   •   graphite',(.032,.033,.034),'Fibre',146.,25.3,.721,.046,.091,.182,.121)
    surface('woven','Pillar   •   light woven fabric',(.263,.261,.248),'Fibre',111.,21.2,.694,.054,.072,.196,.157)
    surface('carpet','Graphite velour',(.0183,.0193,.021),'Fibre',394.,96.5,.823,.052,.201,.148,.084)
    surface('alc','Charging tray   •   microsuede',(.032,.033,.037),'Fibre',176.,45.,.687,.068,.189,.211,.137)
    surface('belt','Woven restraint',(.019,.0193,.0199),'Fibre',92.,21.4,.52,.045,.099,.323,.082)
