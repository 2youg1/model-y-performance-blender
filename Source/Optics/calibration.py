"""Optional reference fit. Input data are not required to build the car. See the accompanying notes."""
from physical import *
from scipy.interpolate import CubicSpline
from pathlib import Path
import os
import xlrd
from scipy.optimize import least_squares
source=Path(os.environ.get('NIST_DATA','reference'))
def rows(f):
    sheet=xlrd.open_workbook(source/(f+'.xls')).sheets()[0]
    return np.array([sheet.row_values(i) for i in range(58,sheet.nrows)],float)
def samples(b,wl=532):
    s1,s2,s3=xlrd.open_workbook(source/(b+'o.xls')).sheets()
    # The 6 degree bistatic scan rotates the sample from 0 to -60 degrees.
    # Specular reflection is centred at -3 degrees. Average incident polarizations.
    bist=np.array([[x,x+6,0,.5,(s2.cell_value(i,1)+s3.cell_value(i,1))*.5] for i in range(4,65) if abs((x:=s2.cell_value(i,0))+3)>=2])
    out=np.array([[*s1.row_values(i)[:3],.5,(s1.cell_value(i,4)+s1.cell_value(i+9,4))*.5] for i in range(3,12)])
    data=[bist]
    # In-plane STARR scans are at 0 degrees polarizer setting with a Brewster dip.
    for t in 'hs':
        a=rows(b+t)
        a=a[(a[:,0]==wl)&(a[:,4]>.006)]
        # Re-centre the sample tilt with the measured highlight centroid.
        peak=a[np.abs(a[:,1]+a[:,2])<3]
        delta=np.average(peak[:,1]+peak[:,2],weights=np.maximum(peak[:,4]-np.where(b=='f',.7,1.8),0))
        a=a[np.abs(a[:,1]+a[:,2]-delta)>3.4]
        i,o=a[:,1]-delta/2,a[:,2]-delta/2
        data.append(np.stack([i,o,i*0,i*0+1,a[:,4]],axis=1))
    return data+[out]
def metrics(r):
    return '%4.2f%% med. abs., %4.2f%% P90, %4.2f%% log RMS'%(np.median(abs(np.expm1(r)))*100,np.quantile(abs(np.expm1(r)),.9)*100,np.mean(r*r)**.5*100)
def solve(b='c',n=1.51,wl=532,s0=.004,verbose=True,dist=(False,False,True),absorb=.0):
    groups=samples(b,wl)
    def prep(a):
        i,o,phi,pol,y=a.T
        v=exterior(*np.radians((i,o,phi)))
        return lambda x: np.log(paint(v,[n,s0,absorb,*x],pol,True,dist)/y)
    errs=[prep(a) for a in groups]
    u,w=np.polynomial.legendre.leggauss(80);u=(u+1)*.5
    vv=exterior(0,np.arccos(u),0.)
    sheet=xlrd.open_workbook(source/'he.xls').sheets()[int(b=='f')]
    xy=np.array([sheet.row_values(i) for i in range(8,sheet.nrows)])
    he=CubicSpline(*xy.T)(wl)
    def hemi0(x):return pi*np.dot(w*u,paint(vv,[n,s0,absorb,*x],coat=False,distribution=dist))+fresnel(1,n)
    # Use a fixed split by incident angle. Reserve every other scan.
    sel=(((groups[2][:,0]+1)//5).astype(int)%2==0) & (abs(groups[2][:,2])<1.)
    def fun(x):
        r0=errs[0](x)
        return np.r_[errs[1](x),errs[2](x)[sel],22*(hemi0(x)-he),.7*(r0-np.median(r0)),60*max(x[0]+x[1::2].sum()-.96,0.)]
    x=[.13,.33,.085,.19,.151,.25,.241]
    l=[.024,.001,.054,.001,.105,.001,.11];h=[.55,.95,.18,.95,.33,.95,.56]
    r=least_squares(fun,x,bounds=(l,h),loss='soft_l1',f_scale=.08)
    p=[n,s0,absorb,*r.x]
    if verbose:
        print(b,dist,r.x.round(5),r.x[0]+sum(r.x[1::2]),round(hemi0(r.x),4),'target',he.round(4))
        for a,f,g in zip(['Bistatic (relative shape in loss)','STARR / wide','STARR / near','Other instrument, out of plane'],errs,groups):
            print('   ',a,len(g),metrics(f(r.x)),round(np.exp(np.median(f(r.x))),4))
        print('   Angular holdout',(~sel).sum(),metrics(errs[2](r.x)[~sel]))
    return p
if __name__=='__main__':
 for d in ((False,False,True),):
    for b in 'cf':solve(b,dist=d)
