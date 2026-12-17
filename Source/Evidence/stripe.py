from board import *
from scipy.ndimage import gaussian_filter
def compare(prefix,where,thumb=None):
    P=Panel(1800,1468)
    P.heading('06','STRIP REFLECTION','用一条灯带照出橘皮纹','镜头、视角、底色层和光源固定。关掉微起伏后，真实曲面的主体弧度仍然保留。三幅图的对比度处理完全相同。')
    inputs=[]
    for j in range(3):
        v=cv.imread(str(prefix)+'_'+str(j)+'.png',-1)
        inputs.append(v[:,:,:3][:,:,::-1].astype('f')*(255./65535))
    clean=lambda v:cv.GaussianBlur(v,(0,0),1.5)
    a,b,c=inputs=[clean(q) for q in inputs]
    def byte(v):return np.clip(np.round(v),0.,255.).astype(np.uint8)
    for j,(n,a0,t) in enumerate([('A    光顺表面',a,'关闭清漆起伏，保留钣金弧度。'),('B    清漆网格',b,'沿法线真实移动顶点。'),('C    整车材质',c,'由相同的高度场计算法线。')]):
        x=62+j*565
        P.t(x,259,n,29,ink,'b')
        P.im(x,285,byte(a0),(546,307))
        P.scale(x+22,552,546*5/28,'5 mm')
        P.t(x,636,t,23)
    P.t(62,715,'灯带暗边   /   同位置放大',30,ink,'b')
    P.t(1737,715,'区域宽约 8.0 mm，三图采用完全相同的显示比例',24,grey,'','rs')
    x0=149;w0=270;y0=73;h0=207
    for j,v in enumerate(inputs):
        # Position label is in the margin, not superimposed on the patch.
        v=v[y0:y0+h0,x0:x0+w0]
        P.im(62+565*j,747,byte(v),(546,419))
        P.scale(86+565*j,1128,546*1000/(w0*28/944*1000),'1 mm')
    P.t(62,1235,'读图时，沿着斜向明暗交界看。B 与 C 在相同位置出现波动，说明起伏来自材料表面。',29,teal,'b')
    P.t(62,1293,'如果整条高光偏移，先检查钣金截面和灯位。若位置吻合、边缘过平，再看波纹的波长与振幅。',26)
    P.foot('Cycles 同一相机输出，横向视野 28 mm。三图统一使用 1.5 像素标准差的高斯平滑，以抑制采样噪声。未单独提亮或锐化。','MODEL Y   /   Paint_Lab.blend   •   01    /    材质试验，非原厂显微照片。完整输出保留在 Gallery/Material。')
    P.save(where,thumb)
if __name__=='__main__':
    import sys
    compare(*sys.argv[1:])
