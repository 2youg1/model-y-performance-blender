"""Geometric toolkit. Dimensions and curves in mm. All Blender data in metres."""
import os,sys,math,time
from pathlib import Path
import numpy as np
from numpy import sin, cos, pi, sqrt, exp, tanh, abs, sign, arctan2
from scipy.interpolate import CubicSpline, PchipInterpolator, make_interp_spline
import bpy
from mathutils import Matrix,Vector,Quaternion,Euler
D=Path(__file__).resolve().parent
DEST=D.parent
A=np.asarray
V=lambda *a: np.array(a,float)
L=np.linspace
O=V(2398,0,0)
X=V(1,0,0); Y=V(0,1,0); Z=V(0,0,1)
def co(v): return (A(v)-O)*.001
def P(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
def mix(a,b,t): return a+(b-a)*t
def clip(t): return np.clip(t,0.,1.)
def smooth(t):
    f=clip(t);return f*f*(3.-2.*f)
def ease(a,b,t):return smooth((t-a)/(b-a))
def mag(p): return np.linalg.norm(p,axis=-1)
def norm(p):return p/np.maximum(mag(p)[...,None],1.e-13)
def dot(p,q):return (p*q).sum(axis=-1)
def cross(p,q):return np.cross(p,q)
def powabs(x,t): return sign(x)*abs(x)**t
def gauss(a,s):return exp(-(a/s)**2)
def grid(u,v):
    if np.isscalar(u):u=L(0,1,u)
    if np.isscalar(v):v=L(0,1,v)
    return np.meshgrid(u,v,indexing='ij')
def st(*args):return np.unique(np.round(np.concatenate([L(a,b,n) for a,b,n in args]),12))
def arc(n,offset=0): return L(0,2*pi,n,endpoint=False)+offset
def spl(data,bc='natural'):
    d=A(data,float);return CubicSpline(d[:,0],d[:,1] if d.shape[1]==2 else d[:,1:],bc_type=bc)
def pch(data):
    d=A(data,float);return PchipInterpolator(d[:,0],d[:,1] if d.shape[1]==2 else d[:,1:])
def curve(data,n=40,cyclic=False,style=0):
    d=A(data,float)
    if cyclic:d=np.vstack((d,d[0]))
    s=np.r_[0,mag(np.diff(d,axis=0)).cumsum()]; s=s/s[-1]
    ts=L(0,1,n,endpoint=not cyclic) if np.isscalar(n) else n
    return (PchipInterpolator(s,d) if style==1 else CubicSpline(s,d,bc_type='periodic' if cyclic else 'natural'))(ts)
def bez(ctrl,t):
    t=A(t)[...,None]; p=list(A(ctrl))
    while len(p)>1:p=[mix(a,b,t) for a,b in zip(p,p[1:])]
    return p[0]
def corners(data,rad=4,n=6,step=0):
    # Closed polygon filleted at its vertices. Resample lines so it can follow curved surfaces.
    p=A(data,float);r=np.broadcast_to(rad,(len(p),));q=[]
    for i,v in enumerate(p):
        a=p[i-1]-v;b=p[(i+1)%len(p)]-v
        ra=min(r[i],mag(a)*.49,mag(b)*.49)
        if ra<.0001:q.append(v);continue
        q.extend(bez([v+norm(a)*ra,v,v+norm(b)*ra],L(0,1,n)))
    if step:
        f=[]
        for i,a in enumerate(q):
            b=q[(i+1)%len(q)]
            f.extend(L(a,b,max(1,math.ceil(mag(a-b)/step)),endpoint=False))
        q=f
    return A(q)

class Asset:
    def __init__(self):
        self.cols={};self.mat={};self.parent=None;self.group='';self.matslots={}
        self.scene=None;self.root=None;self.car=None;self.side=1
    def reset(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.__init__()
        self.scene=bpy.context.scene;self.scene.name='01   /   Platinum    ·    Studio'
        self.car=bpy.data.collections.new('MODEL Y    /    PERFORMANCE')
        self.scene.collection.children.link(self.car)
        self.group='00   Controls'
        self.root=empty('MODEL Y  |  Master',O,None,'CIRCLE',.32)
        self.parent=self.root
G=Asset()
def coll(key=None):
    k=key or G.group
    if isinstance(k,bpy.types.Collection):return k
    if k in G.cols:return G.cols[k]
    bits=k.split('/')
    parent=coll('/'.join(bits[:-1])) if len(bits)>1 else G.car
    c=bpy.data.collections.new(bits[-1]);parent.children.link(c)
    G.cols[k]=c
    if len(bits)==1:c.color_tag=f'COLOR_0{(sum("/" not in z for z in G.cols)-1)%8+1}'
    return c
def obj(name,data,origin,par='auto',group=None):
    o=bpy.data.objects.new(name,data)
    coll(group).objects.link(o)
    if par=='auto':par=G.parent
    if par:
        o.parent=par
        c=np.zeros(3);p=par
        while p:
            c+=A(p.location);p=p.parent
        o.location=co(origin)-c
    else:o.location=co(origin)
    return o
def empty(name,origin=O,par='auto',form='PLAIN_AXES',size=.08,group=None):
    o=obj(name,None,origin,par,group);o.empty_display_type=form;o.empty_display_size=size
    return o
def material(m):return G.mat[m] if isinstance(m,str) else m
def mods(o,sub=0,thick=0,bevel=0,bs=3,weighted=True,angle=26,**kwargs):
    if sub:
        m=o.modifiers.new('Curvature  |  Catmull-Clark','SUBSURF')
        m.levels=min(1,sub);m.render_levels=sub;m.show_only_control_edges=True
    if thick:
        m=o.modifiers.new('Skin  |  %.2f mm'%thick,'SOLIDIFY');m.thickness=thick*.001;m.offset=-1.
        m.use_even_offset=False;m.use_quality_normals=True
    if bevel:
        m=o.modifiers.new('Highlight roll  |  %.2f mm'%bevel,'BEVEL');m.width=bevel*.001;m.segments=bs
        m.limit_method='ANGLE';m.angle_limit=math.radians(angle);m.use_clamp_overlap=False
        m.harden_normals=True;m.miter_outer='MITER_ARC'
        if weighted:
            m=o.modifiers.new('Face weighted normals','WEIGHTED_NORMAL');m.keep_sharp=True
    return o
def mesh(name,verts,faces,mat,origin=None,smooth=True,uv=None,matids=None,reverse=False,par='auto',group=None,**kw):
    v=A(verts,dtype=float).reshape(-1,3)
    if not np.isfinite(v).all():raise ValueError(name+'  invalid coordinates')
    if origin is None: origin=(v.min(axis=0)+v.max(axis=0))/2.
    odata=bpy.data.meshes.new(name)
    if isinstance(faces,np.ndarray) and faces.ndim==2:
        f=faces[:,::-1] if reverse else faces
        odata.vertices.add(len(v));odata.vertices.foreach_set('co',np.ascontiguousarray((v-origin)*.001,np.float32).ravel())
        odata.loops.add(f.size);odata.polygons.add(len(f))
        odata.loops.foreach_set('vertex_index',np.ascontiguousarray(f,np.int32).ravel())
        odata.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype=np.int32))
        odata.update(calc_edges=True)
    else:
        f=[tuple(reversed(ff)) for ff in faces] if reverse else faces
        odata.from_pydata(((v-origin)*.001).tolist(),[],f)
        odata.update()
    if smooth:odata.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    if mat is not None:
        for m in mat if isinstance(mat,(list,tuple)) else [mat]:odata.materials.append(material(m))
    if matids is not None:
        odata.polygons.foreach_set('material_index',np.ascontiguousarray(matids,dtype=np.int32).ravel())
    if uv is not None:
        uv=A(uv).reshape(-1,2);layer=odata.uv_layers.new(name='Surface UV')
        if len(uv)==len(v):
            ix=np.empty(len(odata.loops),np.int32);odata.loops.foreach_get('vertex_index',ix)
            uv=uv[ix]
        layer.data.foreach_set('uv',np.ascontiguousarray(uv,np.float32).ravel())
    o=obj(name,odata,origin,par,group)
    return mods(o,**kw)
def gridface(n,m,cu=False,cv=False):
    i,j=np.meshgrid(np.arange(n-1+int(cu)),np.arange(m-1+int(cv)),indexing='ij')
    k=(i+1)%n;l=(j+1)%m
    return np.stack([i*m+j,k*m+j,k*m+l,i*m+l],axis=-1).reshape(-1,4)
def derv(a,axis=0,closed=False):
    if closed:return (np.roll(a,-1,axis=axis)-np.roll(a,1,axis=axis))*.5
    return np.gradient(a,axis=axis,edge_order=min(a.shape[axis]-1,2))
def normals(q,cu=False,cv=False):
    return norm(cross(derv(q,0,cu),derv(q,1,cv)))
def needflip(q,direction,cu=False,cv=False):
    n=normals(q,cu,cv)
    if callable(direction):direction=direction(q)
    return np.sum(dot(n,direction))<0
def patch(name,q,mat,guide=None,cu=False,cv=False,cap=False,reverse=False,uv=True,**kw):
    q=A(q,dtype=float)
    n,m=q.shape[:2];f=gridface(n,m,cu,cv)
    if guide is not None:reverse=bool(needflip(q,guide,cu,cv))^reverse
    if cap:
        f=f.tolist()
        if cv:f.extend([list(range(m)),list(range(n*m-1,(n-1)*m-1,-1))])
        elif cu:f.extend([list(range((n-1)*m,-1,-m)),list(range(m-1,n*m,m))])
        else:raise ValueError(name+' cap requires cyclic grid')
    if type(uv)==bool and uv:
        if (cu or cv) and not cap:
            # map unwrapped grid so there is no interpolation across a cylindrical seam
            uu,vv=grid(n+int(cu),m+int(cv));ix=gridface(*uu.shape)
            if reverse:ix=ix[:,::-1]
            uv=np.stack((uu,vv),axis=-1).reshape(-1,2)[ix]
        else:
            u,v=grid(n,m);uv=np.stack((u,v),axis=-1)
    elif uv is False:uv=None
    return mesh(name,q,f,mat,reverse=reverse,uv=uv,**kw)
def twin(q):
    # From the vehicle centreline, row 0 along U, to the passenger side.
    return np.concatenate((q[:0:-1]*V(1,-1,1),q),axis=0)
def paired(name,q,mat,guide=None,**kw):
    if guide is not None:
        rev=bool(needflip(q,guide,kw.get('cu',False),kw.get('cv',False)))
    else:rev=kw.pop('reverse',False)
    return tuple(patch(name+'  ·  '+suffix,q*V(1,s,1),mat,reverse=rev^(s<0),**kw) for s,suffix in [(1,'R'),(-1,'L')])
def rect_solid(name,cen,dims,mat,rad=0,rot=None,bs=4,**kw):
    c=A(cen);h=A(dims)*.5
    q=A([[[-1,-1,-1],[-1,1,-1],[1,1,-1],[1,-1,-1]],[[-1,-1,1],[-1,1,1],[1,1,1],[1,-1,1]]])*h
    if rot is not None:
        matx=np.array(Euler(rot).to_matrix()) if A(rot).ndim==1 else A(rot)
        q=q@matx.T
    return patch(name,q+c,mat,cv=True,cap=True,bevel=rad,bs=bs,**kw)
def sphere(name,c,r,mat,rot=None,n=32,k=16,power=1,**kw):
    a,b=grid(arc(n),L(-pi*.5+.0007,pi*.5-.0007,k+1))
    q=powabs(P(cos(a)*cos(b),sin(a)*cos(b),sin(b)),power)*A(r)
    if rot is not None:q=q@A(rot).T
    return patch(name,q+A(c),mat,cu=True,cap=True,**kw)
def basis(axis):
    d=norm(A(axis));a=norm(cross(Y if abs(d[1])<.92 else Z,d));return a,cross(d,a),d
def turn(name,c,axis,profile,mat,n=64,cyclic=False,cap=False,theta=0,**kw):
    a,b,d=basis(axis);t=arc(n,theta)
    r,h=A(profile).T
    q=A(c)+(cos(t[:,None])*a+sin(t[:,None])*b)[:,None,:]*r[None,:,None]+d*h[None,:,None]
    return patch(name,q,mat,cu=True,cv=cyclic,cap=cap,**kw)
def cyl(name,c,axis,r,h,mat,n=48,rad=0,**kw):
    return turn(name,c,axis,[(r,-h*.5),(r,h*.5)],mat,n,cap=True,bevel=rad,**kw)
def tubegrid(path,r,n=8,closed=False,up=None):
    p=A(path);d=norm(derv(p,0,closed))
    if up is None:
        seed=np.eye(3)[np.argmin(np.max(abs(d),axis=0))]
        if np.max(abs(d@seed))>.965:
            a=[basis(d[0])[0]]
            for v in d[1:]:a.append(norm(a[-1]-v*dot(v,a[-1])))
            a=A(a)
        else:a=norm(cross(seed,d))
    else:a=norm(cross(up,d))
    b=cross(d,a);t=arc(n)[None,:,None];r=A(r)
    if r.ndim:r=r[:,None,None]
    return p[:,None,:]+r*(a[:,None,:]*cos(t)+b[:,None,:]*sin(t))
def tube(name,path,r,mat,n=8,closed=False,up=None,**kw):
    return patch(name,tubegrid(path,r,n,closed,up),mat,cu=closed,cv=True,cap=not closed,reverse=True,**kw)
def tubepair(name,path,r,mat,n=8,closed=False,up=None,**kw):
    return paired(name,tubegrid(path,r,n,closed,up),mat,cu=closed,cv=True,cap=not closed,reverse=True,**kw)
def batch(name,grids,mat,cu=False,cv=False,reverse=False,**kw):
    vs=[];fs=[];idx=0
    for q in grids:
        n,m=q.shape[:2];vs.append(q.reshape(-1,3));fs.append(gridface(n,m,cu,cv)+idx);idx+=n*m
    return mesh(name,np.concatenate(vs),np.concatenate(fs),mat,reverse=reverse,**kw)
def segments(name,paths,r,mat,n=6,closed=False,up=None,**kw):
    return batch(name,[tubegrid(p,r,n,closed,up) for p in paths],mat,closed,True,True,**kw)
def extrusion(name,outline,vec,mat,bevel=0,**kw):
    p=A(outline);q=np.stack((p,p+vec))
    return patch(name,q,mat,guide=lambda w:w-w.mean((0,1)),cv=True,cap=True,bevel=bevel,**kw)
def ribbon(name,path1,path2,mat,**kw):
    return patch(name,np.stack((path1,path2),axis=1),mat,**kw)
def flipy(p):return p*V(1,-1,1)
def seam(name,path,width=3,mat='gap',pair=False,**kw):
    return (tubepair if pair else tube)(name,path,width*.5,mat,n=10,**kw)
def matset(ob,materialkey):
    ob.data.materials.clear();ob.data.materials.append(material(materialkey))
