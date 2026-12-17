from transport import *
def pairs(B,wi,wo,phi):
    g=prepare(cos(wo),sin(wo),sin(wi)*cos(phi),sin(wi)*sin(phi),cos(wi))
    q=coefficients(B,wo[:,0])
    return kernel(g,q)/np.maximum(1e-6,cos(wi)),target(g[-1])
def stats(B):
    u=np.linspace(.045,1,52)[:,None]
    pc=pi*(np.arange(33)+.5)/33
    i,p=[b.reshape(1,-1) for b in np.meshgrid(np.arccos(u[:,0]),pc,indexing='ij')]
    f,t=pairs(B,i,np.arccos(u),p)
    rev=f.reshape(len(u),len(u),-1).transpose(1,0,2).reshape(f.shape)
    for what,ref in [('accuracy',t),('reciprocity',rev)]:
        E=abs(f-ref)
        a=E/(.5*(f+ref))
        w=cos(i)*u
        print(what,'relative',np.percentile(a,[50,90,95,99,100]).round(4),'L1',round((E*w).sum()/(w*ref).sum(),5),'L2',round((((E*w)**2).sum()/((w*ref)**2).sum())**.5,5))
    for i0 in [2,6,9,16,22,31,40,50]:
        e=abs(f[i0]-t[i0])/t[i0]
        print(round(np.degrees(np.arccos(u[i0,0])),1),np.percentile(e,[50,90,95,99,100]).round(4))
if __name__=='__main__':
    import sys
    for b in (sys.argv[1:] or ['solution']): print(b);stats(np.load(b+'.npy'))
