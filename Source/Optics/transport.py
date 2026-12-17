"""Constrained least squares with smooth changes in the scattering kernel.
The end points are normal and near-grazing ray angles. All lobes stay non-negative.
"""
from projection import *
from scipy.linalg import solve,block_diag
def system(n,w,tail=1.0):
    # First part of each bin samples in solid angle. The extra samples concentrate
    # around the specular axis to improve resolution of the peak, including at normal incidence.
    theta=np.linspace(0,pi*.5-1.e-4,n)[:,None]
    a=(np.arange(w)+.5)/w
    u,v=[q.flatten()[None,:] for q in np.meshgrid(a,a)]
    si=sin(theta);ci=cos(theta)
    cosf=cos(pi*v);sinf=sin(pi*v)
    m=sqrt(1-u*u)
    x=-m*cosf;y=m*sinf;z=u
    ph=.80*v**1.65;x=np.c_[x,-m*cos(ph)];y=np.c_[y,m*sin(ph)];z=np.c_[z,z]
    # Azimuthally uniform rays about the specular direction.
    ru=u**1.45*.80
    x2=sin(ru)*cosf*ci-cos(ru)*si;z2=sin(ru)*cosf*si+cos(ru)*ci
    x=np.c_[x+0*ci,x2];y=np.c_[y+0*ci,sin(ru)*sinf+0*ci];z=np.c_[z+0*ci,z2]
    mask=z>.0001
    x=np.where(mask,x,0);y=np.where(mask,y,0);z=np.where(mask,z,1)
    g=prepare(ci,si,x,y,z)
    trans=(1-fresnel(ci,COAT[0]))
    t=target(g[-1])*z/trans
    scale=mask*sqrt(100/(w*w))/(sqrt(.007+t)+.005)
    scale=scale*(1+tail*np.sqrt(.005/(.00048+t)))
    scale[:,2*w*w:]*=.62
    return theta,g,t,trans,scale
def kernel(g,pars,basis=False):
    zz,xx,x,y,z,hx,hy,hz,v=g
    results=[damp(z)]
    for k in range(1,pars.shape[1],4):
        log_a,tilt,stretch=np.split(pars[:,k+1:k+4],3,axis=1)
        ax2=exp(2*(log_a+stretch));ay2=exp(2*(log_a-stretch))
        c,s=cos(tilt),sin(tilt)
        mu_o,tu_o=zz*c+xx*s,xx*c-zz*s
        mu_i,tu_i=z*c+x*s,x*c-z*s
        mu_h,tu_h=hz*c+hx*s,hx*c-hz*s
        lam_o=lam(ax2*(tu_o/mu_o)**2,False)
        lam_i=lam((ax2*tu_i*tu_i+ay2*y*y)/(mu_i**2+1e-14),False)
        t=mu_h*mu_h+1e-14
        D=exp(-(tu_h*tu_h/ax2+hy*hy/ay2)/t)/(pi*sqrt(ax2*ay2)*t*t)
        f=D/(4*mu_o*(1+lam_o+lam_i))
        results.append(np.where((mu_i>0)&(mu_h>0),f,0.))
    if basis:return np.stack(results,axis=-1)
    return sum(b*w[:,None] for b,w in zip(results,pars[:,[0,*range(1,pars.shape[1],4)]].T))
def compress(n=31,w=15,iters=65,terms=3):
    theta,g,t,T,scale=system(n,w)
    if terms==3:p0=np.array([.037,.092,np.log(.135),0,0,.119,np.log(.229),0,0,.071,np.log(.412),0,0])
    elif terms==4:p0=np.array([.037,.052,np.log(.109),0,0,.11,np.log(.18),0,0,.078,np.log(.295),0,0,.05,np.log(.49),0,0])
    elif terms==5:p0=np.array([.034,.031,np.log(.104),0,0,.078,np.log(.158),0,0,.082,np.log(.241),0,0,.055,np.log(.342),0,0,.038,np.log(.49),0,0])
    elif terms==6:p0=np.array([.034,.019,np.log(.091),0,0,.052,np.log(.121),0,0,.073,np.log(.185),0,0,.058,np.log(.263),0,0,.048,np.log(.351),0,0,.031,np.log(.48),0,0])
    m=len(p0)
    lag=np.array([.05]+[.05,.2,.11,.2]*terms)[None,:]
    B=np.eye(n);d2=np.diff(B,axis=0,n=2)
    d1=np.diff(B,axis=0)
    mat=(.072*(n/31)**2)**2*d2.T@d2+(.008*n/31)**2*d1.T@d1
    tcost=np.broadcast_to([.03]+[.014,.004,.018,.01]*terms,(n,m)).copy()
    # Boundary conditions for an isotropic film at normal incidence.
    tcost[0,3::4]=1000
    tcost[0,4::4]=1000
    tcost[:2,4::4]+=.035
    tcost[:2,3::4]+=.013
    regular=np.kron(mat,np.eye(m))+np.diag(tcost.flatten()**2)
    lower=np.tile([.0001]+[.0009,np.log(.055),0,-.67]*terms,(n,1))
    upper=np.tile([.112]+[.281,np.log(.953),.49,.67]*terms,(n,1))
    lower[:,3::4]=-.36*(pi*.5-theta)
    x0=np.broadcast_to(p0,(n,m)).copy()
    x=x0.copy()
    x[:,2::4]+=sin(theta)**4*np.linspace(.49,.33,terms)[None,:]
    x[:,3::4]+=sin(theta)**5*np.linspace(.14,.02,terms)[None,:]
    x[:,4::4]-=sin(theta)**4*.14
    x[:,1::4]*=1-.44*sin(theta)**2
    def err(x):
        p=kernel(g,x)
        dd=(p-t)*scale
        # Penalty on directional albedo (hemisphere samples only)
        bias=55*np.mean(p[:,:w*w]-t[:,:w*w],axis=1)
        order=np.minimum(0.,np.diff(x[:,2::4],axis=1)-.117)
        caps=np.maximum(0.,x[:,2::4]+np.abs(x[:,4::4])+.005)
        return np.c_[dd,bias,order*.16,caps*6.]
    def merit(x,rr):
        dist=((x-x0)/lag).ravel()
        return (rr*rr).sum()+dist@regular@dist
    damp=.023;start=time.time()
    for it in range(iters):
        r=err(x)
        E=merit(x,r)
        grad=np.empty((n,m,r.shape[1]))
        for j in range(m):
            dx=np.zeros((1,m));dx[0,j]=1.e-5*lag[0,j]
            grad[:,j,:]=(err(x+dx)-r)/1.e-5
        A=block_diag(*(grad@grad.transpose((0,2,1))))+regular
        b=(grad@r[:,:,None]).ravel()+regular@((x-x0)/lag).ravel()
        for s in range(12):
            step=solve(A+np.eye(n*m)*damp,b,assume_a='pos').reshape((n,m))
            change=np.clip(x-step*lag,lower,upper)
            E1=merit(change,err(change))
            if E1<E:
                x=change;damp*=.52;break
            damp*=4.
        if it%5==0:print(it,round(E,7),round(E1,7),round(damp,7),round(time.time()-start,1),flush=True)
        if E-E1<1e-8:break
    # Cycles clamps each slope component to [0,1] separately, after applying stretch.
    x[:,2::4]=np.minimum(x[:,2::4],-np.abs(x[:,4::4])-.002)
    return np.c_[theta,x]
def coefficients(base,theta):
    q=CubicSpline(base[:,0],base[:,1:],axis=0)(theta)
    q[:,0]=np.maximum(0.,q[:,0])
    q[:,1::4]=np.maximum(0.,q[:,1::4])
    q[:,[0,*range(1,q.shape[1],4)]]*=(1.-fresnel(cos(theta),COAT[0]))[:,None]
    return q
def check(base):
    ts=np.linspace(0,pi*.5-.002,56)
    q=coefficients(base,ts);err=[]
    for i,t in enumerate(ts):
        e=measure(t,q[i],72)
        err.append(e)
        if i%5==0:print('%5.2f'%np.degrees(t),e.round(4),q[i].round(4).tolist(),flush=True)
    print('max',np.max(err,0).round(4),'mean',np.mean(err,0).round(4))
if __name__=='__main__':
    x = compress(n=55, terms=6, w=23)
    np.save('solution.npy', x)
    check(x)
