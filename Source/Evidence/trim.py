"""Resolve ventilation pitch independent of the direction of the room lighting.
Locations refer to a 2250 px-wide reference. Only translation for the crops.
"""
from board import *
from scipy.ndimage import gaussian_filter,maximum_filter
def score(src,xy,n=112):
    rgb0=np.asarray(src)
    a=cv.cvtColor(rgb0,cv.COLOR_RGB2GRAY)
    x,y=xy;v=a[y-n//2:y+n//2,x-n//2:x+n//2].astype('f')
    # Work in display luma here to compare what is visible, not linear reflectance.
    q=v/np.maximum(gaussian_filter(v,3.),2.)-1.
    win=np.hanning(n);h=2.*abs(np.fft.fftshift(np.fft.fft2(q*win[:,None]*win[None,:])))/win.sum()**2
    yy,xx=(np.indices((n,n))-n//2)/n
    good=(maximum_filter(h,size=5)==h)&(xx>.17)&(xx<.37)&(abs(yy)<.105)
    i,j=np.unravel_index(np.argmax(h*good),h.shape)
    return [q.std()*100.,1./np.hypot(xx[i,j],yy[i,j]),np.arctan2(yy[i,j],xx[i,j])*180/np.pi]
def draw(ref,orig,new,path,thumb=None):
    p=Panel(1858,1500)
    p.heading('09','PERFORATION','浅灰座椅的孔阵与包边','同一扇驾驶门视角，按徽章下沿配准。实拍的光线、镜头与车内配置有差别。两版模型固定相机和环境。')
    crops=[rgb(ref).crop((1316,465,2026,1033)),rgb(orig),rgb(new)]
    names=['A    实拍局部','B    初版孔阵','C    修订孔阵']
    detail=['右边缘可见通风孔延伸到折面。','孔口偏小，侧翼的滚边有断点。','孔口加宽，侧翼重新分片并包边。']
    for j,c in enumerate(crops):
        x=62+583*j
        p.t(x,258,names[j],30,ink,'b')
        p.im(x,283,c,(568,454))
        p.t(x,781,detail[j],24,grey)
        # A common local contrast gain helps see the warp and weft, but no
        # extra sharpening, independent exposure or histogram normalisation.
        a=np.asarray(c,dtype=np.float32)
        g=cv.cvtColor(a,cv.COLOR_RGB2GRAY)
        g=g/np.maximum(4.,cv.GaussianBlur(g,(0,0),3.))-1.
        mask=np.uint8(np.clip(np.rint(153.+1214.*g[210:312,271:484]),0.,255.))
        p.im(x,892,Image.fromarray(mask).resize((568,272),Image.Resampling.LANCZOS))
        values=np.asarray([score(c,q) for q in [(212,324),(359,268),(453,364),(256,405),(372,461)]])
        print(names[j],np.round(values,3))
        c1,c2,c3=np.median(values,axis=0)
        p.t(x,1218,'%.2f %%'%c1,35,teal,'mb')
        p.t(x+174,1218,'%.2f px'%c2,35,ink,'mb')
        p.t(x+376,1218,'%+.1f°'%c3,35,ink,'mb')
    p.t(62,854,'局部放大    /    消去大尺度明暗，统一放大纹理起伏',29,ink,'b')
    p.t(62,1288,'下排读数依次为局部亮度起伏、横向主周期和频谱峰值方向。在靠背五个 112 × 112 像素窗口取中位数。',26,ink)
    p.t(62,1344,'C 的孔阵在另一方向仍比照片规则。镜头锐度、照片压缩和渲染采样都会影响读数，不能从中反推原厂孔径。',25,grey)
    p.foot('局部起伏按显示灰度除以高斯平滑值后计算标准差，σ = 3 px。下排只用于辨认细节。上排保留原始明暗关系。','A   © Car and Driver  /  Hearst  •  2026 Tesla Model Y Performance，技术比对用。B、C   Cycles  /  2250 × 1500 画幅局部。')
    p.save(path,thumb)
if __name__=='__main__':
    import sys
    draw(*sys.argv[1:])
