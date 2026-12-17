"""Asymmetric 21-inch summer tyre, dimensions in mm. Generated geometry.
Rows go from the inboard side to the outside. A closed quadrangulated
carcass runs through the drainage channels, transverse cuts and returns.
"""
from form import *
from body import fairstep
from functools import lru_cache
def tread_drop(y,b):
    # Variable crown approaching a controlled, much tighter shoulder radius.
    p=y/(.943*b)
    return .82*p**2+2.67*p**4+9.75*p**14

@lru_cache(2)
def profile(R,B):
    # Outside casing below the tread. Each pair is (radius, distance
    # from centre plane). Radial relief for the flange guard and mould.
    end=R-tread_drop(.943*B,B)
    return spl([(261.,B-19.),(266.,B-14.),(271.,B-8.4),(276.,B-5.1),
                (279.,B-3.75),(281.4,B-2.64),(283.3,B-.82),(285.2,B-.36),
                (286.6,B-.52),(287.65,B-1.01),(289.9,B-2.68),
                (292.7,B-3.43),(296.,B-3.25),(305.,B-1.96),
                (R-37.,B-1.09),(R-30.,B-1.66),(R-25.,B-2.47),
                (R-21.,B-3.54),(R-17.,B-5.),(end,.943*B)],
               bc=((1,1.),(1,-(.943*B)/(1.64+10.68+136.5))))
def wall(R,B,r):return profile(R,B)(r)

def tyre_mesh(w):
    R=w.r;B=w.b
    # Share every station between adjacent belts. Bounded pitch variation
    # keeps the shoulder cuts from lining up in a repetitive radial comb.
    n=66 if not w.rear else 68
    it=np.arange(n)
    widths=1.+.057*np.sin(2*pi*it*19/n)+.048*np.cos(2*pi*it*11/n)+.024*np.sin(2*pi*it*4/n)
    bounds=np.r_[0.,np.cumsum(widths)/widths.sum()*2*pi]
    # Two channel centres per tread pitch, with fine support rows at the lips.
    va=A([-.065,-.048,-.036,-.029,-.025,-.022,-.013,0.,.013,.022,.025,.029,.036,.048,.065])
    vb=A([-.047,-.029,-.018,-.014,-.011,-.007,0.,.007,.011,.014,.018,.029,.047])
    vec=np.r_[0.,.092,.22+va,.399,.552,.681+.0+vb,.807,.925]
    S=(np.arange(n)[:,None]+vec[None,:]).reshape(-1,1)
    idx=S.astype(int);f=S-idx
    t=bounds[idx]+f*np.diff(bounds)[idx];N=len(t)
    # y, depth along radius, shallow wear-bar flag
    seq=[]
    grooves=[(-.571,10.6,7.24),(-.196,9.41,7.32),(.134,8.82,7.31),(.441,7.81,7.1)]
    def belt(a,b,features=()):
        ds=np.r_[np.linspace(a,b,max(6,round((b-a)/3.8))),features]
        for v in np.unique(np.round(ds,6)):
            if seq and v-seq[-1][0]<.041:continue
            seq.append((v,0.,0.))
    pos=-.943*B
    for k,(cy,width,dep) in enumerate(grooves):
        middle=cy*B; hw=.5*width
        lim=middle-hw
        # Close axial loops around the transverse slot ends.
        tips=[[-.72,-.697,-.68,-.667,-.636],[-.46,-.445,-.432,-.385,-.347,-.331,-.319],
              [-.114,-.095,-.075,-.056,-.041,-.027,-.015],[.260,.276,.286,.313,.324,.34]][k]
        belt(pos,lim-1.05,[v*B for v in tips if pos<v*B<lim-1.05])
        rim=[(-.51,.028),(-.17,.153),(0.,.462),(.151,1.12),(.86,dep-1.12),(1.08,dep-.62),(1.48,dep-.245),(2.06,dep-.043)]
        for x,h in rim:seq.append((lim+x,h,1.))
        seq.append((middle,dep,1.))
        for x,h in rim[::-1]:seq.append((middle+hw-x,h,1.))
        pos=middle+hw+1.05
    elbow=.633*B
    extra=[elbow+x for x in [-8.,-5.,-2.7,-1.49,-.81,-.49,-.31,-.13,0.,.13,.31,.49,.81,1.49,2.7,5.,8.]]
    extra.extend([B*x for x in [.55,.563,.577,.845,.88,.902,.93]])
    belt(pos,.943*B,extra)
    seq=A(seq)
    # The rounded shoulder and sidewall share an actual edge with the tread.
    radii=st((261.,277.,11),(277.,294.,27),(294.,R-34.,19),(R-34.,R-18.,21),(R-18.,R-tread_drop(.943*B,B),12))[:-1]
    radius=np.r_[radii,R-tread_drop(seq[:,0],B),radii[::-1]][None,:]
    d0=wall(R,B,radii)
    y=np.r_[-d0,seq[:,0],d0[::-1]][None,:]
    trough=np.r_[radii*0.,seq[:,1],radii*0.][None,:]
    m=len(radii);l=len(seq)
    # Pitch-indexed transverse grooves. The outer shoulder turns through
    # a dog-leg into a fine blind sipe. The inner pair are deliberately offset.
    b=y/B
    def inband(lo,hi,roll=.016):
        return fairstep(lo-roll,lo+roll,b)*fairstep(hi+roll,hi-roll,b)
    outer=fairstep(2.1,12.3,radius-(R-24.))
    # Groove width across the mould. The two faces have different closing radii.
    def groove(center,inner,wide):
        a=abs(f-center)
        return .84*fairstep(wide,inner,a)+.16*fairstep(wide+.016,inner-.008,a)
    ma=groove(.22,.011,.042)
    mb=groove(.681,.003,.021)
    held=inband(-1.1,-.68,.031)+inband(.57,1.1,.023)
    shallow=inband(-.48,-.392,.03)+inband(-.356,-.216,.036)
    branch=inband(-.153,-.003,.031)+inband(.16,.294,.021)
    # Mid-belt strakes alternate open and stopped ends.
    cut=ma*(held*5.76+branch*3.16)+mb*(shallow*2.87+inband(.265,.641,.027)*2.49)
    knife=fairstep(.215,.243,f)*fairstep(.695,.665,f)*fairstep(.73,.085,abs(y-elbow))
    cut=(cut+knife*2.85*(1.-np.minimum(1.,cut/5.76)))*outer
    # Taper transverse grooves to the rounded shoulders. Near-vertical
    # tread walls get a predominantly axial cut.
    shoulder=fairstep(.902,.966,abs(b))
    slope=shoulder*.92
    # Rotation phase is a continuous function of transverse position.
    skew=(.013*fairstep(-.64,-.22,b)+.011*fairstep(-.22,.40,b)
          -.0084*fairstep(.455,.88,b)+.0031*fairstep(.84,.953,b)
          +.0053*fairstep(-.94,-.64,b))
    direction=t+skew*fairstep(R-39.,R-18.,radius)
    wear=(.5+.5*cos(8.*direction+.49*b))**208
    # Smooth level-set union of the compound cut edges.
    def join(u,v,h):
        return np.maximum(u,v)+np.maximum(h-abs(u-v),0.)**2*(.25/h) - np.maximum(h-u-v,0.)**2*(.25/h)
    trench=join(trough,cut*cos(slope),1.89)
    trench-=1.63*wear*fairstep(2.25,7.21,trough)
    Yc=y-sign(b)*cut*sin(slope)
    # Shallow mould witness at the centre of the tyre, below the tread edge.
    radius=radius-trench
    q=w.tyre(radius,direction,Yc)
    # Return beneath the beads, up both inner walls and through the inner liner.
    inside=[(258.,B-24.),(256.,B-31.),(258.,B-38.),(267.,B-39.),
            (279.,B-35.),(296.,B-23.),(R-36.,B-15.),(R-25.,B-18.),
            (R-20.,B-25.),(R-16.,B-35.),(R-14.,B-57.),(R-13.8,B-91.)]
    ix=A(inside+[(r,-v) for r,v in inside[::-1]])
    rest=w.tyre(ix[None,:,0],t,ix[None,:,1])
    q=np.concatenate([q,rest],axis=1)
    M=q.shape[1]
    mats=np.zeros((N,M),np.int32)
    mats[:,m-3:m+l+2]=1
    # Closed-loop UV seams at the inner shoulder and at one mould pitch.
    obj=patch(w.label+'   /   tread blocks & carcass',q,['tyre','tread'],matids=mats,cu=True,cv=True,origin=w.c)
    obj['Section']=('275/35 R21 103W XL' if w.rear else '255/35 R21 98W XL')
    obj['Pattern']='Asymmetric, 4 drainage grooves, %d variable pitches. Nominal dimensions, approximate relief.'%n
    return obj
