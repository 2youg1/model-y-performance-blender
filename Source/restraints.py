"""Door opening trim, height-adjuster, upper loop and parked front webbing."""
from body import *
from upholstery import stitch

def build():
    from cabin import plane,shape,linefn
    G.group=GI+'/69   Restraints'
    def centre(z):
        t=clip((z-1050.)/495.)
        return 2614.+54.7*ease(641.,1123.,z)+105.*t
    def wing(z,x):
        return mix(698.5+6.*ease(754.,1029.,z),sideglass(x,z)-78.5,ease(970.,1151.,z))
    def face(z,u):
        w=66.+12.*ease(917.,812.,z)-11.*ease(1112.,1519.,z)
        x=centre(z)+u*w
        return P(x,wing(z,x)+18.*(1.-sqrt(np.maximum(0.,1.-abs(u)**7))),z)
    for lit,l,h in [(False,342.,1047.),(True,1049.,1531.)]:
        z,s=grid(L(l,h,93),L(-1.,1.,43))
        q=face(z,s)
        paired('Pillar   /   '+('woven upper' if lit else 'kick cover'),q,'woven' if lit else 'shell',guide=-Y,thick=24.,bevel=2.84,weighted=False)
        for cut in [q[:,0,:],q[:,-1,:]]:
            tubepair('Pillar   /   weatherstrip',cut+V(0.,8.,0.),8.31,'seal',12)
    u=L(-1.,1.,46)
    tubepair('Pillar   /   trim joint',face(1048.,u)+V(0.,1.,0.),1.68,'seatseam',10)
    # Narrow cavity behind the two door frames, running down to the step.
    z,u=grid(L(340.,1068.,96),L(-1.,1.,22))
    q=P(centre(z)+u*109.,761.+21.*ease(397.,839.,z),z)
    paired('Pillar   /   opaque return',q,'skirt',guide=-Y,thick=21.,bevel=4.)
    for sg in [-1.,1.]:
        def lift(a,h,d=0.):
            z=1299.+h;x=centre(z)+a
            return P(x,sg*(wing(z,x)-d),z)
        p=corners([(-41.,-76.),(41.,-76.),(41.,77.),(-41.,77.)],17.,9,5.)
        q=lift(p[:,0],p[:,1],.65)
        tube('Upper anchor   /   slider gap',q,.927,'seatseam',8,True,Y)
        f=plane(lift(0.,-31.,9.5),X+sg*Y*.02,Z+X*.21-sg*Y*.332)
        p=corners([(-42.,-18.),(42.,-18.),(40.,23.),(-39.,27.)],14.,11,5.)
        shape('Belt guide   /   cap',p,f,-16.,29.,'woven',6.7)
        p=corners([(-34.,-14.),(34.,-14.),(34.,.3),(-34.,-.34)],6.2,8,5.)
        shape('Belt guide   /   slot',p,f,12.,2.4,'trim',.71)
        p=corners([(-35.,-8.),(35.,-8.),(33.,7.),(-33.,7.)],6.,8)
        shape('Belt guide   /   insert',p,f,12.,2.76,'woven',.774)
        # Vary twist and transverse crown continuously through the upper slot.
        a=f(0.,-10.71,14.4)
        top=V(a[0],abs(a[1]),a[2])
        path=curve([top,top+V(-2.,-5.,-13.),(2691.,659.,1176.),(2654.,678.,1015.),(2627.,681.,805.),(2612.,677.,602.),(2608.,673.,401.)],126)
        u=L(-1.,1.,15)
        side=norm(cross(derv(path),Y))
        twist=-.107*gauss(path[:,2]-793.,153.)
        side=side*cos(twist[:,None])+Y*sin(twist[:,None])
        q=path[:,None,:]+side[:,None,:]*u[None,:,None]*23.25
        q+=P(0.,.64*u*u,0.)
        q*=V(1.,sg,1.)
        patch('Front   /   shoulder belt',q,'belt',guide=-sg*Y,thick=1.25,bevel=.35,weighted=False)
        for col in [0,-1]:
            tube('Front   /   woven selvedge',q[:,col,:],.568,'belt',7)
        hand=plane([2621.,sg*677.,811.],X,Z)
        p=corners([(-33.,-24.),(33.,-24.),(35.,9.),(-32.,12.)],11.,7)
        shape('Front   /   latch',p,hand,-4.,9.,'skirt',3.)
        a=corners([(-18.,-58.),(17.,-58.),(17.,-20.),(-18.,-20.)],4.,6)
        shape('Front   /   tongue',a,hand,-2.,4.,'darksteel',1.2)
        b=corners([(-9.,-49.),(9.,-49.),(9.,-39.),(-9.,-39.)],2.,6)
        shape('Front   /   tongue slot',b,hand,-2.52,5.04,'gap',1.)
