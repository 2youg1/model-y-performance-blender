"""Convert the bundled Bfont into geometry; map in a metric tangent plane or on a sidewall."""
from form import *
def text_mesh(name,txt,mapping,height,width,mat,depth=.25,shear=0,tracking=1,bevel=0.,rev=False):
    font=bpy.data.curves.new(name,'FONT')
    font.body=txt;font.align_x='CENTER';font.align_y='CENTER'
    font.size=1.;font.space_character=tracking;font.shear=shear
    font.extrude=depth*.5*.72/height
    if bevel:
        font.bevel_depth=bevel*.72/height;font.bevel_resolution=1
    font.resolution_u=5
    temp=bpy.data.objects.new(name+' layout',font)
    bpy.context.scene.collection.objects.link(temp)
    dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(temp.evaluated_get(dg),depsgraph=dg)
    bpy.data.objects.remove(temp,do_unlink=True)
    bpy.data.curves.remove(font)
    pts=np.array([v.co[:] for v in me.vertices])
    fs=[list(f.vertices) for f in me.polygons]
    bpy.data.meshes.remove(me)
    lo=pts.min(0);hi=pts.max(0)
    size=np.ptp(pts,axis=0);k=(pts-(lo+hi)*.5)/np.maximum(size,1.e-6)
    q=mapping(k[:,0]*(width or height*size[0]/size[1]),k[:,1]*height,k[:,2]*depth)
    return mesh(name,q,fs,mat,smooth=False,reverse=rev)
