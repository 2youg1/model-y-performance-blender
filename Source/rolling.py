"""Pose controls and ground-relative tyre contact. No runtime script handlers."""
from body import *
travel='Travel m'
steer='Steering deg'
def controls():
    for prop,desc,minimum,maximum,low,high in [
        (travel,'Distance travelled along the road. Positive values spin the wheels forwards.',-500000.,500000.,-10.,10.),
        (steer,'Equivalent steer angle at the centreline. Positive values steer the front wheels left.',-24.,24.,-20.,20.)]:
        G.root[prop]=0.
        G.root.id_properties_ui(prop).update(min=minimum,max=maximum,soft_min=low,soft_max=high,description=desc,precision=3,default=0.)
def drive(ob,axis,prop,exp):
    f=ob.driver_add('rotation_euler',axis)
    d=f.driver;d.type='SCRIPTED'
    a=d.variables.new();a.name='distance' if prop==travel else 'angle';a.type='SINGLE_PROP'
    a.targets[0].id=G.root;a.targets[0].data_path='["'+prop+'"]'
    d.expression=exp
def carrier(tag,c,rear,sg):
    ob=empty(tag+'   /   '+('Upright' if rear else 'Steering pivot'),c,G.root,'ARROWS',.11)
    if not rear:
        # The steering arm goes to the virtual rear axle centre (Ackermann geometry).
        t='tan(angle*0.0174532925199433)'
        drive(ob,2,steer,'atan('+t+'/(1.0'+('+' if sg>0 else '-')+'0.28304498*'+t+'))')
    return ob
def spin(ob,rear,sg=-1):
    drive(ob,1,travel,('' if sg>0 else '-')+'distance/'+('.35798' if rear else '.35115'))
def contact(tag,c,parent,parts):
    # Ground-fixed, steered deformation in mm. The uncut tread envelope
    # determines lift at every (x,y), including the rubber *under* the
    # grooves. This preserves tread depth through the entire contact patch.
    from pneumatic import tread_drop
    from scipy.ndimage import spline_filter
    rear=c[0]>2000.
    b=137.5 if rear else 127.5
    R=266.7+.70*b
    loc=c.copy();loc[2]=55.
    g=bpy.data.lattices.new(tag+'   /   Pneumatic footprint')
    nx,ny,nz=43,37,19
    g.points_u=nx;g.points_v=ny;g.points_w=nz
    step=V(11.,8.,10.)
    ob=obj(tag+'   /   Contact patch',g,loc,parent,GW+'/54   Contact patches')
    ob.scale=step*.001
    ob.display_type='WIRE';ob.hide_render=True;ob.hide_select=True
    for attr in ('interpolation_type_u','interpolation_type_v','interpolation_type_w'):
        setattr(g,attr,'KEY_BSPLINE')
    xyz=np.empty(nx*ny*nz*3,np.float32)
    g.points.foreach_get('co',xyz)
    base=xyz.reshape(nz,ny,nx,3)
    x,y,z=np.moveaxis(base*step,-1,0);z+=loc[2]
    rho=R-tread_drop(np.clip(y,-.949*b,.949*b),b)
    bottom=c[2]-sqrt(np.maximum(200.,rho**2-x*x))
    # Smooth transition out of contact. The first 9 mm of core follows
    # the surface without crushing the canals or flattening the wear marks.
    q=bottom+.75
    lift=.5*(np.hypot(q,2.48)-q)+.75*fairstep(10.,-3.,bottom)
    lift-=.096*fairstep(.0,-5.25,bottom)
    lift+=.38*fairstep(.76*b,.911*b,abs(y))*fairstep(1.5,-3.,bottom)
    lift*=fairstep(40.,9.,bottom)*fairstep(61.,10.,z-bottom)
    # Elastic sidewall bulge peaks well outside the central contact land.
    bulge=sign(y)*(4.6 if rear else 4.15)*fairstep(.76*b,.985*b,abs(y))
    bulge*=gauss(z-31.,35.)*gauss(x,104.)*fairstep(126.,87.,z)
    warp=P(0.,spline_filter(bulge,3),spline_filter(lift,3))
    g.points.foreach_set('co_deform',np.ascontiguousarray(base+warp/step,'float32').ravel())
    for part in parts:
        mod=part.modifiers.new('Loaded footprint  /  body space','LATTICE');mod.object=ob
    ob['Deflection mm']=R-c[2]
    return ob
