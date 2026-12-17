"""Create the signed scene-linear coefficient map for Blender's native closures.
Only material data enter this step. Shader colours are RGB reflectances, not sRGB.
"""
from transport import *
def spectral(base,w=25):
    n=base.shape[0]
    theta,g,t,T,scale=system(n,w,tail=.7)
    x=base[:,1:]
    basis=kernel(g,x,True)
    weights=list(range(1,x.shape[1],4));weights.insert(0,0)
    gain=x[:,weights]
    A=basis*gain[:,None,:]*scale[...,None]
    A0=np.swapaxes(A,1,2)
    rgb=[]
    for depth in DYE:
        ft=target(g[-1],depth)*g[-1][0]/T
        central=exp(-(depth-DYE[1])*(1/sqrt(1-(sin(theta)/COAT[0])**2)+1.084))
        d=((ft-central*t)*scale)[...,None]
        reg=.017*np.eye(len(weights))
        ratios=np.linalg.solve(A0@A+reg,A0@d)[:,:,0]+central
        rgb.append(ratios)
    return np.stack(rgb,-1)
def bake(base,width=1025):
    ts=np.linspace(0,pi*.5,width)
    x=coefficients(base,ts)
    ratio=CubicSpline(base[:,0],spectral(base),axis=0)(ts)
    energy=x[:,[0,*range(1,x.shape[1],4)]]
    rgb=energy[...,None]*ratio
    # Shape channels. Perceptual roughness, tan of the tilt, signed anisotropy.
    log_a,tilt,stretch=x[:,2::4],x[:,3::4],x[:,4::4]
    anisotropy=np.sign(stretch)*(exp(-abs(stretch))-1)
    shape=np.stack([exp(log_a*.5),np.tan(tilt),anisotropy],axis=2)
    atlas=np.concatenate([rgb,shape],axis=1).transpose(1,0,2)
    assert np.isfinite(atlas).all() and atlas[:1+(atlas.shape[0]-1)//2].min()>-1e-10
    return atlas.astype(np.float32)
if __name__=='__main__':
    base=np.load('solution.npy')
    atlas=bake(base)
    print(atlas.shape,atlas.min(),atlas.max(),atlas[:7,0,:].sum(axis=0))
    np.save('coefficients.npy',atlas)
