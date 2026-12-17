"""2 x 2 twill. Repeat measured on the developed surface, in mm."""
from form import *
import finishes
REPEAT=26.4
def chart(q,closed=False):
    # Arc length about the middle station and distance along each section.
    # The repeating textile follows the dashboard and the door contours.
    n,m=q.shape[:2]
    spine=q[:,m//2,:]
    u=np.r_[0,mag(np.diff(spine,axis=0)).cumsum()]
    v=np.column_stack([np.zeros(n),np.cumsum(mag(np.diff(q,axis=1)),1)])
    if closed:
        # Retain transverse pitch as the airfoil narrows at the tips.
        w=np.mean(v[n//2-6:n//2+6],axis=0)
        v=mix(np.tile(w,(n,1)),v,.19)
    return np.stack(np.broadcast_arrays(u[:,None],v),axis=-1)/REPEAT
def tile(n=768):
    from scipy.ndimage import gaussian_filter
    # The red channel encodes tow reflectance, green relief, blue azimuth.
    r=np.random.default_rng(1702)
    def field(x,y):
        q=gaussian_filter(r.normal(size=(n,n)),(x,y),mode='wrap')
        return q/q.std()
    v,u=(np.mgrid[0:n,0:n]+.5)*(16./n)
    u+=.009*field(21.,91.)+.006*field(33.,7.)
    v+=.011*field(90.,20.)+.005*field(7.,32.)
    i=np.floor(u);j=np.floor(v)
    vertical=(i-j)%4.<2.
    # Each group crosses two parallel bundles, then passes under the next pair.
    s=2.*np.where(vertical,u-i-.5,v-j-.5)
    t=np.where(vertical,(v-i+2.)%4.-2.,(u-j-1.)%4.-2.)
    filament=np.where(vertical,field(44.,.47),field(.47,44.))
    flat=np.maximum(0.,1.-abs(s)**6.)**.273
    lift=np.maximum(0.,1.-abs(t)**2.8)**.42
    profile=clip(.12+.35*flat+.39*lift+.029*filament)
    slope=(.054*(1.-flat)+.24*abs(t)**4.)
    colour=clip((.11+.27*flat+.18*lift+vertical*.243+.068*filament-slope)*(.68+.32*flat))
    data=np.stack([colour,profile,vertical,np.ones_like(s)],axis=-1).astype('float32')
    im=bpy.data.images.new('Composite   /   2×2 twill   •   CHA',width=n,height=n,float_buffer=False,alpha=False)
    im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(data.ravel())
    im.update();im.file_format='PNG';im.pack()
    im['Repeat mm']=REPEAT;im['Tow pitch mm']=REPEAT/16.
    return im
def setup():
    m,n,p,out=finishes.pbr('cf','03   /   2×2 carbon   •   Clear resin',(.025,.027,.029),.457,.332,.682,.188,aniso=.676)
    uv=n.node('TexCoord',-1514,433,'Developed panel')
    tex=n.node('TexImage',-1266,433,'Warp   /   weft',image=tile(),extension='REPEAT')
    n.put(tex,'Vector',uv.outputs['UV'])
    sep=n.node('SeparateXYZ',-937,417,'C  /  H  /  A')
    n.put(sep,0,tex.outputs[0]);c,h,axis=sep.outputs[:3]
    col=n.ramp(c,[(.04,(.003,.0032,.0041)),(.23,(.009,.0096,.0106)),(.93,(.043,.045,.052))],-624,456,'Carbon strands','LINEAR')
    n.put(p,'Base Color',col)
    n.put(p,'Normal',n.bump(h,.813,.000159,-519,124,'Buried weave'))
    tangent=n.node('Tangent',-548,-388,'Fibre direction',direction_type='UV_MAP',uv_map='Surface UV')
    n.put(p,'Tangent',tangent.outputs[0])
    n.put(p,'Anisotropic Rotation',n.math('MULTIPLY',axis,.25,-519,-172,'Crossed axes'))
    normal=n.node('NewGeometry',-214,-142,'Smooth resin above fibres')
    n.put(p,'Coat Normal',normal.outputs['Normal'])
