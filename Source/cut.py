"""Trim charted, curved panels without a volume Boolean.

The boundary and its support loops are sampled directly. A Delaunay band
connects to the underlying quad lattice only where it is cut.
"""
from form import *
from scipy.spatial import Delaunay,cKDTree
import shapely as sh
def inside(points,poly):
    xy=A(points);p=A(poly);r=np.zeros(len(xy),bool)
    if not len(r):return r
    i=np.where(np.all((xy>=p.min(0))&(xy<=p.max(0)),axis=1))[0]
    a=xy[i,0];b=xy[i,1];ins=np.zeros(len(i),bool)
    for j,(x,y) in enumerate(p):
        x0,y0=p[j-1]
        if abs(y-y0)<1.e-10:continue
        hit=((b>y0)!=(b>y))&(a<x0+(x-x0)*(b-y0)/(y-y0))
        ins^=hit
    r[i]=ins
    return r
def offset(poly,r):
    p=A(poly);q=np.roll(p,-1,0)-p
    area=(p[:,0]*q[:,1]-p[:,1]*q[:,0]).sum()
    a=norm(q[:,::-1]*V(1,-1))*np.sign(area)
    b=(a+np.roll(a,1,0))/2
    outer=p+b*r/np.maximum(dot(b,b)[:,None],.15)
    if r>=0.:return outer
    # On a sufficiently small corner an offset would cross the medial axis. Fillet
    # these corners before lofting, preserving winding and the original vertex count.
    dotp=dot(q,np.roll(outer,-1,0)-outer)
    if np.min(dotp)>0 and sh.is_valid(sh.Polygon(outer)):return outer
    ring=sh.Polygon(p).buffer(r,quad_segs=10,join_style=1)
    if ring.geom_type=='MultiPolygon':ring=max(ring.geoms,key=lambda geom:geom.area)
    if ring.is_empty:raise ValueError('Inset radius exceeds the inradius')
    if (area>0)!=sh.is_ccw(ring.exterior):ring=sh.reverse(ring)
    line=sh.LineString(ring.exterior.coords)
    # Project the input samples onto the new boundary. A small amount of arclength
    # redistribution protects against quads of zero area at a collapsed corner.
    u=sh.line_locate_point(line,sh.points(p),normalized=True)
    u=np.unwrap(u*2*pi)/(2*pi)
    v=np.r_[0.,np.cumsum(mag(q))]
    v=v[:-1]/v[-1]
    u=np.maximum.accumulate(u)
    u=np.minimum(u,u[0]+1.)
    u=mix(u,v+np.median(u-v),.155)
    return sh.get_coordinates(sh.line_interpolate_point(line,u%1.,normalized=True))
def trimfill(p,holes,clean=4.0,margin=1.4):
    n,m=p.shape[:2]
    p=p.reshape(-1,2)
    keep=np.ones(len(p),bool);sups=[]
    for hole in holes:
        ring=offset(hole,margin)
        keep&=~inside(p,ring)
        keep&=cKDTree(ring).query(p)[0]>clean
        sups.extend([ring,hole])
    # Gather faces from the intact lattice
    f=gridface(n,m)
    f=f[keep[f].all(1)]
    remap=np.cumsum(keep)-1
    quads=remap[f]
    rest=np.concatenate([p[keep]]+sups)
    tri=Delaunay(rest)
    triq=tri.simplices
    # Quads are intentionally retained in all regular sections.
    # Drop any whole cells on the narrow transition band touched by a support loop.
    trikeep=np.ones(len(triq),bool)
    full=np.zeros(len(rest),bool);full[:keep.sum()]=True
    original=np.r_[np.where(keep)[0],np.full(len(rest)-keep.sum(),-100*m)]
    ti=original[triq]
    mm=ti.min(1)
    mi=(ti//m).min(1)*m+(ti%m).min(1)
    fullcell=np.zeros(n*m,bool);fullcell[f[:,0]]=True
    hit=full[triq].all(1)&fullcell[np.maximum(mi,0)]&(np.ptp(ti//m,axis=1)==1)&(np.ptp(ti%m,axis=1)==1)
    count=np.bincount(mi[hit],minlength=n*m)
    # Non-Delaunay lattice edges at non-uniform stations are kept as triangles.
    trikeep[hit]=count[mi[hit]]!=2
    quads=quads[count[f[:,0]]==2]
    # Reject any triangles outside the upper or lower limit of the original chart.
    aa=p.reshape(n,m,2)
    triq=triq[trikeep];mid=rest[triq].mean(1)
    keep=np.ones(len(mid),bool)
    for hole in holes:keep&=~inside(mid,hole)
    if np.all(np.diff(aa[:,0,0])>0) and np.all(np.diff(aa[:,-1,0])>0):
        keep&=(mid[:,1]>np.interp(mid[:,0],aa[:,0,0],aa[:,0,1])-1.e-6)
        keep&=(mid[:,1]<np.interp(mid[:,0],aa[:,-1,0],aa[:,-1,1])+1.e-6)
    triq=triq[keep]
    return rest,quads.tolist()+triq.tolist()
def chart(name,p,holes,surf,mat,flip=False,clean=4.,margin=1.5,both=False,**kw):
    pts,faces=trimfill(p,holes,clean,margin)
    q=surf(pts[:,0],pts[:,1])
    uv=(pts-pts.min(0))/np.maximum(np.ptp(pts,axis=0),.001)
    if both:
        return [mesh(name+'  ·  '+key,q*V(1,s,1),faces,mat,reverse=flip^(s<0),uv=uv,**kw) for s,key in [(1,'R'),(-1,'L')]]
    return mesh(name,q,faces,mat,reverse=flip,uv=uv,**kw)
def trimring(name,outline,surf,mat,profile,guide=None,both=True,**kw):
    # profile = (planar margin, outward distance)
    qs=[]
    for d,e in profile:
        p=offset(outline,d)
        qs.append(surf(p[:,0],p[:,1],e))
    q=np.stack(qs,1)
    return (paired if both else patch)(name,q,mat,guide=guide,cu=True,**kw)
def inset(name,outline,surf,mat,dist=0,flip=False,both=True,step=8,**kw):
    p=A(outline);lo=p.min(0);hi=p.max(0)
    x,y=np.meshgrid(np.arange(lo[0],hi[0],step),np.arange(lo[1],hi[1],step))
    pts=np.c_[x.ravel(),y.ravel()]
    pts=np.vstack((p,pts[inside(pts,p)&(cKDTree(p).query(pts)[0]>step*.67)]))
    # A constrained triangle mesh preserves every boundary edge on the smoked
    # optical shields, handle centres and deep side openings, including concavities.
    from mathutils.geometry import delaunay_2d_cdt
    points,edges,faces,*_=delaunay_2d_cdt(pts.tolist(),[],[list(range(len(p)))],2,1.e-5)
    pts=A(points)
    f=A(faces,dtype=np.int32)
    if not len(f):raise ValueError('No inside triangles '+name)
    v=surf(pts[:,0],pts[:,1],dist)
    if both:
        return [mesh(name+'  ·  '+key,v*V(1,s,1),f,mat,reverse=flip^(s<0),**kw) for s,key in [(1,'R'),(-1,'L')]]
    return mesh(name,v,f,mat,reverse=flip,**kw)
