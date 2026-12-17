"""Fair a free-form stamping as a height graph over a nonuniform 2-D chart.

The chart need not be rectangular in space. Fixed perimeter curves, first-order
boundary normals and local bending penalties are imposed independently. Physical
units are mm throughout. Neither screen space nor illumination enters the solve.
"""
import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.interpolate import RectBivariateSpline
from numpy.linalg import norm
from functools import lru_cache
def _line(n,k):
    if k==1:
        d=sp.diags([-.5,.5],[-1,1],shape=(n,n),format='lil')
        d[0,:3]=[-1.5,2.,-.5];d[-1,-3:]=[.5,-2.,1.5]
    if k==2:
        d=sp.diags([1.,-2.,1.],[-1,0,1],shape=(n,n),format='lil')
        d[0,:3]=[1.,-2.,1.];d[-1,-3:]=[1.,-2.,1.]
    return d.tocsr()
def S(x):return sp.diags(np.asarray(x).ravel(),format='csr')
def derivative(n,m,k):return sp.kron(_line(n,k),sp.eye(m),format='csr'),sp.kron(sp.eye(n),_line(m,k),format='csr')
class Fairing:
    def __init__(self,q,frame,smooth=(.055,.055)):
        self.shape=n,m=q.shape[:2]
        self.N=N=n*m
        self.frame=np.array(frame,float)
        self.project=self.frame[2]
        assert np.allclose(self.frame@self.frame.T,np.identity(3))
        self.u,self.v=[i.ravel() for i in np.indices((n,m))]
        self.free=np.nonzero((self.u>0)&(self.v>0)&(self.u<n-1)&(self.v<m-1))[0]
        self.ds,self.dt=derivative(n,m,1)
        self.dss,self.dtt=derivative(n,m,2)
        self.dst=self.ds@self.dt
        self.q0=q.reshape(N,3)
        self.q=self.q0.copy()
        if smooth:
            # Smooth the parameterisation inside the fixed perimeter. Treat all
            # three components alike, preserving linear surfaces exactly.
            Lap=self.dss*(smooth[0]*n)**2+self.dtt*(smooth[1]*m)**2
            f=self.free
            self.q[f]+=spsolve((sp.eye(N,format='csr')-Lap)[f][:,f],(Lap@self.q0)[f])
        x,y,z=(self.q@self.frame.T).T
        self.x,self.y,self.h=x,y,z
        xs,ys=self.ds@x,self.ds@y
        xt,yt=self.dt@x,self.dt@y
        J=xs*yt-xt*ys
        self.jac=J
        J=np.maximum(.3,J)
        self.weight=np.sqrt(np.minimum(2.,J/np.median(J)))
        # Consistent first and second derivatives in actual chart coordinates.
        sx,tx,sy,ty=yt/J,-ys/J,-xt/J,xs/J
        dx=S(sx)@self.ds+S(tx)@self.dt
        dy=S(sy)@self.ds+S(ty)@self.dt
        ss,st,tt=[d-S(d@x)@dx-S(d@y)@dy for d in (self.dss,self.dst,self.dtt)]
        self.gx=dx;self.gy=dy
        self.xx=S(sx*sx)@ss+S(2.*sx*tx)@st+S(tx*tx)@tt
        self.xy=S(sx*sy)@ss+S(sx*ty+sy*tx)@st+S(tx*ty)@tt
        self.yy=S(sy*sy)@ss+S(2.*sy*ty)@st+S(ty*ty)@tt
        self.lhs=[];self.rhs=[]
    def unknown(self):return self.q.reshape(*self.shape,3)
    def insist(self,mat,rhs):
        self.lhs.append(mat[:,self.free]);self.rhs.append(rhs)
    def bend(self,lx,ly):
        x,y=np.broadcast_arrays(lx,ly,np.ones(self.shape))[:2];x=x.ravel();y=y.ravel()
        for M,k in [(self.xx,x*x),(self.xy,2.**.5*x*y),(self.yy,y*y)]:
            f=self.free;w=self.weight[f]*k[f]
            b=S(w)@M[f]
            self.insist(b,-b@self.h)
    def guide(self,z,stiff=1.):
        # z is the scalar error along self.project to the target surface.
        w=np.broadcast_to(stiff,self.shape).ravel()*self.weight
        self.insist(S(w),w*np.broadcast_to(z,self.shape).ravel())
    def tangent(self,edge,ns,penalty):
        j,k=edge
        ids=np.reshape(np.arange(self.N),self.shape)
        i=(ids[k,:] if j==0 else ids[:,k]).ravel()
        d=(self.ds if j==0 else self.dt)[i]
        g=d@self.q
        f=(np.broadcast_to(penalty,(len(i),))/np.maximum(1.,norm(g,axis=-1))).ravel()
        self.insist(S((ns@self.project)*f)@d,-(g*ns).sum(-1)*f)
    def fit(self):
        m=sp.vstack(self.lhs,format='csr')
        b=np.concatenate(self.rhs)
        pos=spsolve((m.T@m).tocsc(),m.T@b)
        self.delta=np.zeros(self.N);self.delta[self.free]=pos
        q=self.q+self.delta[:,None]*self.project[None,:]
        self.coords=q.reshape(*self.shape,3)
        return self.coords
def sampler(q):
    u,v=[np.linspace(0,1,n) for n in q.shape[:2]]
    bs=[RectBivariateSpline(u,v,x) for x in np.moveaxis(q,-1,0)]
    def sample(t,s):
        return np.stack([b(t,s,grid=False) for b in bs],-1)
    return sample
