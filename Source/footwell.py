"""Foot mats and toe plates with satin binding, buttons and textile facing."""
from body import *
from cut import offset,inset,trimring
from upholstery import stitch

def build():
    for j,outline in enumerate([
        [(1428.,169.),(1771.,144.),(1934.,158.),(1952.,239.),(1954.,597.),(1892.,679.),
         (1625.,680.),(1534.,639.),(1443.,625.),(1423.,534.),(1416.,241.)],
        [(2621.,175.),(2721.,154.),(2755.,32.),(2875.,24.),(3001.,71.),(3011.,587.),
         (2941.,676.),(2677.,672.),(2645.,608.),(2580.,575.),(2559.,414.),(2624.,368.)]]):
        p=offset(corners(outline,29.,11,7.),-.34)
        key=('Front' if not j else 'Rear')+' mat   /   '
        for s in [-1.,1.]:
            def surf(x,y,d=0.):
                h=375.+4.7*gauss(x-(1423. if not j else 2970.),93.)
                h+=10.*ease(611.,693.,y)+.65*gauss(y-246.,96.)+.37*sin(.083*x+.015*y)
                return P(x,s*y,h+d)
            inset(key+'pile',p,surf,'carpet',0.,s<0,False,8.,thick=9.4)
            trimring(key+'woven binding',p,surf,'coal',[(2.,-7.),(1.82,-.56),(.62,1.3),(-1.,1.9),(-6.,1.46),(-7.7,.79),(-8.,-.44)],Z,False)
            seam=surf(*offset(p,-4.7).T,1.54)
            stitch(key+'bound edge',np.r_[seam,seam[:1]],4.12,.424,'belt')
            for y in (257.,523.):
                v=surf(1834. if not j else 2836.,y,0.)
                cyl(key+'floor retainer',v,Z,12.5,5.86,'skirt',43,rad=1.62)
                cyl(key+'turned insert',v+Z*3.,Z,8.4,1.33,'seal',39,rad=.59)
                rect_solid(key+'slot',v+Z*3.45,[9.6,2.51,.95],'gap',.31)
    from cabin import plane,shape,linefn
    rest=plane([1492.,-593.,433.],Y,Z-X*.71)
    p=corners([(-42.,-79.),(38.,-74.),(41.,99.),(-32.,91.)],16.,11,6.)
    shape('Dead pedal   /   backing',p,rest,-47.,51.,'dash',4.1)
    shape('Dead pedal   /   upper',offset(p,-5.),rest,3.,3.,'carpet',1.32)
    linefn('Dead pedal   /   binding',offset(p,-4.8),rest,5.2,1.26,'belt')
