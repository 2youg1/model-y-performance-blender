"""Compare meshed and surface-normal versions of exactly the same relief."""
from board import *
def cmap(value,limit=1.55):
    stops=np.array([[17,42,73],[49,125,157],[231,239,238],[214,128,68],[134,47,40]])
    x=np.array([-1.,-.45,0.,.45,1.])*limit
    return np.stack([np.interp(value,x,q) for q in stops.T],-1).round().astype(np.uint8)
def plot(pth,f,preview=None):
    data=np.load(pth/'gradients.npz')
    m=data['mesh'];s=data['shader']
    rms=lambda v:np.sqrt((v*v).sum(-1).mean())
    r=np.corrcoef(m.ravel(),s.ravel())[0,1]
    P=Panel(1800,1360)
    P.heading('05','CLEAR FILM','清漆微起伏能保留多少？','尾门徽标外侧同一块曲面。扣除光顺轮廓后，查看左右方向的法线偏移。两图共用色标，蓝色向左，橙色向右。')
    P.t(62,257,'A    实体网格   /   顶点按真实高度起伏',29,ink,'b')
    P.t(913,257,'B    整车材质   /   法线按相同高度场偏转',29,ink,'b')
    for x,v in zip([62,913],[m,s]):
        P.im(x,281,cmap(v[...,0]),(825,464))
        P.scale(x+23,281+427,825*5/28,'5 mm')
    P.t(62,805,'A 与 B 的差值   /   仅此图放大 12 倍',28,ink,'b')
    P.im(62,830,cmap((m-s)[...,0]*12),(516,290))
    P.im(590,830,cmap(np.linspace(1.55,-1.55,290)[:,None].repeat(20,1)))
    for v,y in zip(['+1.55','0','−1.55'],[841,981,1119]):P.t(622,y,v,19,grey,'m')
    P.t(590,1150,'mrad',19,grey,'m')
    x=760
    P.t(x,805,'同一块 28 × 15.75 mm 区域的数值检查',28,ink,'b')
    for j,(caption,num,t) in enumerate([('法线偏移的均方根',f'{rms(m):.3f}   /   {rms(s):.3f}','mrad     A / B'),('双向偏移相关系数',f'{r:.4f}','Pearson   r'),('两者差值的均方根',f'{rms(m-s):.3f}','mrad     A − B')]):
        y=883+j*76
        P.t(x,y,caption,26,grey);P.t(1116,y,num,33,teal,'mb')
        P.t(1737,y,t,23,grey,'m','rs');P.line(x,y+21,1737,y+21,w=1)
    P.t(x,1100,'差异主要来自最细的波纹。整车镜头可用法线版本。',25,ink)
    P.t(x,1144,'当镜头需要观察真实高度、轮廓或遮挡时，切换到网格样片。',25,ink)
    P.t(62,1226,'本项比较两种实现的一致性。高度场来自同一套合成数据，相关度不代表与原厂车漆的相似度。',26,teal,'b')
    P.foot('Cycles 以 32 位浮点 EXR 输出法线，1440 × 810 像素。每像素约 19.4 µm。统计使用两个切向分量，不另加模糊。','MODEL Y   /   Paint_Lab.blend    •    01    /    显示范围 ±1.55 mrad，差值图实际范围 ±0.129 mrad，超出部分截断。')
    P.save(f,preview)
if __name__=='__main__':
    import sys
    plot(Path(sys.argv[1]),sys.argv[2],sys.argv[3] if len(sys.argv)>3 else None)
