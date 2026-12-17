"""Normal offset applied on a smooth, even basis across the two wings."""
import numpy as np
from scipy.interpolate import make_interp_spline as mis
from functools import lru_cache
from body import pos,fairstep
@lru_cache(maxsize=1)
def planbasis():
    # Quintic interpolation with fixed centre odd derivatives and outer value + two derivatives.
    knots=np.array([0.,139.,258.,359.,452.,552.,640.,705.,760.,812.,867.,934.,990.,1030.])
    z=np.zeros(len(knots)-1)
    return mis(knots,np.r_[np.eye(len(z)),z[None,:]],k=5,bc_type=([(1,z),(3,z)],[(1,z),(2,z)]))
@lru_cache(maxsize=1)
def highbasis():
    knots=np.array([0.,.16,.343,.53,.724,.89,1.])
    z=np.zeros(len(knots))
    return mis(knots,np.eye(len(z)),k=5,bc_type=([(3,z),(4,z)],[(3,z),(4,z)]))
def modes(a,z,fold):
    a,z=np.broadcast_arrays(a,z)
    f=fold(a)
    v=(z-f)/(308.-22.*fairstep(441.,718.,a))
    v=pos(v,2.7/290.)-pos(v-1.025,.129)
    return planbasis()(a),highbasis()(v)
def displacement(a,z,fold,co):
    x,h=modes(a,z,fold)
    return np.sum((x@co.reshape(x.shape[-1],h.shape[-1]))*h,axis=-1)

# Normal offsets in original millimetres, plan stations by height station.
coeff=np.array([
    [-0.173329, -0.575972, -0.814203, -0.311652,  0.876420,  1.177912, -0.237121],
    [-0.411530, -1.260747, -1.506292, -0.627824,  1.311298,  1.871866,  0.111017],
    [-0.807426, -2.558955, -3.392144, -1.359754,  1.622945,  3.433540,  0.033372],
    [-0.511166, -3.205064, -4.328762, -2.298248,  2.028812,  3.395287, -0.882932],
    [ 0.162124, -2.748366, -3.680821, -1.587540,  1.862752,  1.955385, -2.796417],
    [ 0.780064, -1.311051, -1.079440,  0.213019,  1.539295,  1.076464, -1.462912],
    [ 0.044404, -0.069745,  0.430710,  0.816344,  0.686793, -0.105083, -1.428336],
    [ 1.537980,  0.253739, -0.218889, -0.146134, -0.014276, -0.188999, -0.670904],
    [ 6.295092,  2.148022,  0.193069,  0.003050,  0.690974,  1.757118,  1.917602],
    [ 8.515416,  4.296542,  1.882381,  1.358226,  2.112965,  3.658210,  4.408863],
    [ 6.783415,  4.377001,  1.751774,  0.839945,  2.037924,  4.704976,  6.075228],
    [ 2.836190,  1.967603,  0.503552, -0.138567,  1.277158,  4.201525,  5.471821],
    [ 0.456950,  0.350002,  0.000326, -0.199856,  0.153131,  0.887839,  1.293571],
])
