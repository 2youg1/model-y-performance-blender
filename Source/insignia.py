"""Original outline geometry for the script, wheel centre and performance trim."""
from form import *
def letters(name,plane,height,step,mat,depth=.7):
    # TESLA wordmark outlines, local baseline at -0.5, cap height +0.5
    top=[(-.82,.5),(.82,.5),(.70,.32),(-.70,.32)]
    t=[(-.82,.5),(.82,.5),(.70,.32),(.11,.32),(.11,-.5),(-.11,-.5),(-.11,.32),(-.7,.32)]
    s=[(.775,.5),(.647,.319),(-.55,.319),(-.55,.11),(.742,.11),(.742,-.39),(.636,-.5),(-.75,-.5),(-.63,-.314),(.538,-.314),(.538,-.087),(-.756,-.087),(-.756,.382),(-.639,.5)]
    l=[(-.74,.5),(-.536,.5),(-.536,-.314),(.742,-.314),(.617,-.5),(-.74,-.5)]
    a=[(-.726,.103),(.726,.103),(.726,-.5),(.523,-.5),(.523,-.087),(-.523,-.087),(-.523,-.5),(-.726,-.5)]
    e=[top,[(-.735,.095),(.735,.095),(.635,-.095),(-.635,-.095)],[(-.817,-.316),(.817,-.316),(.69,-.5),(-.69,-.5)]]
    for off,polys in [(-2,[t]),(-1,e),(0,[s]),(1,[l]),(2,[top,a])]:
        for j,p in enumerate(polys):
            uv=A(p)*height
            x=uv[:,0]+step*off;z=uv[:,1]
            pts=plane(x,z,0)
            vec=np.mean(plane(x,z,depth)-pts,axis=0)
            extrusion(name+'   /   '+'TESLA'[off+2]+str(j+1),pts,vec,mat,min(.085*height,depth*.22))
def Tmark(name,c,up,right,diameter,mat,depth=.7):
    a=norm(A(up));b=norm(A(right));n=norm(cross(b,a))
    body=[(0,.267),(.076,.355),(.23,.335),(.36,.302),(.489,.25),(.458,.163),(.397,.112),(.374,.186),(.282,.218),(.196,.22),(.126,.189),(.079,.133),(.055,.006),(0,-.493)]
    crest=[(0,.499),(.144,.49),(.27,.469),(.39,.441),(.525,.393),(.505,.306),(.362,.359),(.224,.393),(.076,.412),(0,.414)]
    for j,p in enumerate([body,crest]):
        pts=A(p+[( -x,y) for x,y in p[-2:0:-1]])*diameter
        q=A(c)+pts[:,0,None]*b+pts[:,1,None]*a
        extrusion(name+'   /   '+['spine','crest'][j],q,n*depth,mat,bevel=min(diameter*.0065,depth*.2),bs=2)
# A radial inlay. Dimensions below are in layout coordinates and are scaled to each badge.
# Each entry gives the outer tip, the start fraction and the width at the outer end.
motif=[
 (7,5,.57,4),(81,49,.38,2.6),(91,12,.08,7),(149,57,.31,3),
 (140,8,.41,4.),(161,4,.46,16.),(230,11,.47,5.7),(258,3,.79,3.),(284,4,.35,5.2),
 (303,2,.57,4.2),(338,3,.386,16.),(365,3,.55,3.),(380,25,.74,3.),
 (427,3,.34,5.8),(458,3,.55,4.3),(526,3,.68,3.3),(439,45,.41,4.2),
 (511,26,.42,4.6),(605,9,.39,9.5),(680,20,.51,3.9),(682,42,.19,21.),
 (682,71,.49,2.8),(551,110,.16,4.2),(678,113,.73,5.1),(602,140,.48,4.4),
 (649,158,.53,11.9),(621,178,.28,4.),(682,208,.63,3.3),(682,235,.23,22.),
 (656,251,.57,4.7),(580,255,.32,4.3),(537,258,.58,5.4),(456,242,.46,3.4),
 (430,268,.45,7.1),(409,267,.69,4.2),(374,252,.24,4.2),(356,268,.42,4.5),
 (335,268,.49,4.),(311,268,.40,19.),(281,268,.75,3.3),(246,268,.42,6.),
 (214,268,.43,3.8),(200,247,.48,5.1),(143,258,.32,10.),(23,268,.34,4.7),
 (6,230,.35,20.),(6,208,.58,3.7),(5,172,.39,6.2),(77,141,.29,4.5),
 (6,114,.48,4.9),(6,80,.33,16.8),(33,54,.49,4.7),(173,84,.25,3.3),
 (236,77,.18,3.4),(275,53,.49,3.2),(319,86,.44,3.3),(334,98,.24,4.1),
 (355,60,.29,3.8),(385,78,.61,3.2),(409,98,.26,3.4),(484,104,.47,3.1),
 (448,134,.54,3.6),(382,147,.31,4.1),(426,197,.45,3.6),(372,174,.28,4.4),
 (322,173,.31,2.9),(290,156,.55,4.5),(226,152,.51,3.6),(274,128,.29,3.4)]
def speed(name,plane,width,height,base='lens',trim='bright',front='inlay',seat=False):
    import finishes
    if not 'inlay' in G.mat:
        finishes.pbr('inlay','05   /   Cut silver   •   inlay',(.722,.735,.782),.722,.21,.26,.115)
        finishes.pbr('enamel','05   /   Midnight enamel',(.0065,.01,.016),.18,.208,.58,.11)
    radius=(.056 if not seat else .321)*height
    # Warp both raised sheets to the stamping to avoid flat n-gon caps on a curved badge.
    def plaque(w,h,r,d,th,m):
        t0=2.*r/w
        x=st((-1.,t0-1.,13),(t0-1.,1.-t0,49),(1.-t0,1.,13))*w*.5
        x,t=grid(x,L(-1.,1.,23))
        z=t*(h*.5-r+sqrt(np.maximum(0.,r*r-np.maximum(abs(x)-w*.5+r,0.)**2)))
        q=plane(x,z,d)
        patch(name+'   /   '+m,q,m,guide=plane(x,z,d+1.)-q,thick=th,bevel=min(.172,.195*th),bs=3,weighted=False,angle=55)
    plaque(width,height,radius,1.34,1.74,trim)
    inset=.79 if not seat else 1.86
    plaque(width-2*inset,height-2*inset,radius-inset,1.742,.571,base)
    # Tiny bevels on the raised linework, with a faceted ridge on the wider lines.
    vs=[]; fs=[]
    for ix,(x,y,f,k) in enumerate(motif):
        v=V((x-338.)/690.,(135.-y)/276.)
        k*=height/276.
        v*=V(width-2.86*inset,height-2.86*inset)
        if seat:
            v*=V(.992,.981);k*=1.32
            if ix>=52:continue
        else:v*=.983
        dw=norm(v)[::-1]*V(-1,1)*k*.5
        t,a=grid(L(0.,1.,11),A([-1.,-.75,.42,.84,1.]))
        along=f+(1-f)*t
        crossfade=.31+.69*t if k<1.27 else .072+.928*t
        p=v*along[...,None]+dw*(crossfade*a)[...,None]
        p+=V(-.004*width,.002*height)
        d=1.754+(.069+.042*clip(k-1.))*(1.-a*a)
        q=plane(p[...,0],p[...,1],d)
        idx=len(vs);vs.extend(q.reshape(-1,3));fs.extend(gridface(*q.shape[:2])+idx)
    mesh(name+'   /   metal rays',vs,A(fs),front,smooth=True)
