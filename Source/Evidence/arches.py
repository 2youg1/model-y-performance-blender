"""Compare the same trim edge in three locked perspective views."""
from board import *
import sys
def draw(folder,old,new,path,sm=None):
    pic=Panel(1836,1470)
    pic.heading('02D','OPENINGS   /   ARC','轮眉外缘   ·   正侧与两个斜侧',
        '在各自的匹配机位下叠加新旧轮眉。描边的中心代表边界，黑色轮眉外缘和上方的漆面转折各有一条弧。')
    o=np.load(old);u=np.load(new)
    cols=['#1859CC','#E75E21','#00A68D']
    for k,t in enumerate(['原厂图可辨边缘','上一版轮眉投影','修订版轮眉投影']):
        x=60+325*k;pic.line(x,248,x+72,248,fill=cols[k],w=[15,7,7][k]);pic.t(x+86,257,t,24,ink,'b')
    pic.t(1774,257,'标注数值为原图上的平均绝对误差，单位 px',23,grey,'','rs')
    for row,c in enumerate((895,3785)):
        size=[(350.,239.),(334.,228.),(302.,206.)]
        for col,i in enumerate((1,0,2)):
            base=rgb(Path(folder)/('qs'+['STUD_3QTR','STUD_SIDE','REAR34'][i]+'.png'))
            x=62+col*575;y=335+row*503;w=555;h=370
            key='a%d%d'%(c,i);a=o[key];b=u[key]
            centre=[[[480,307],[221,290],[143,314]],[[1046,281],[945,293],[643,318]]][row][i]
            half=[[151,146,111],[115,150,153]][row][i]
            cutx=round(centre[0]-half);cuty=round(centre[1]-half*2./3.)
            span=2*half;height=round(half*4./3.)
            ps=base.crop((cutx,cuty,cutx+span,cuty+height))
            x1=min(1180-span,max(cutx,0));ps=base.crop((x1,cuty,x1+span,cuty+height))
            pic.t(x,y-19,('前轮' if not row else '后轮')+'    /    '+['正侧','前斜侧','后斜侧'][col],28,ink,'b')
            pic.im(x,y,ps,(w,h))
            valid=(a[:,6]>.5)
            tracks=[a[:,:2],a[:,4:6],b[:,4:6]]
            for k,q in enumerate(tracks):
                p=(q-[x1,cuty])*[w/span,h/height]+[x,y]
                good=valid & (p[:,0]>x+6) & (p[:,0]<x+w-6) & (p[:,1]>y+6) & (p[:,1]<y+h-6)
                ids=np.flatnonzero(good)
                for group in np.split(ids,np.where(np.diff(ids)>1)[0]+1):
                    if len(group)<2:continue
                    pp=list(map(tuple,p[group]))
                    pic.d.line(pp,cols[k],width=[15,6,5][k],joint='curve')
            vals=[np.mean(np.abs(xx[valid,8])) for xx in [a,b]]
            pic.t(x,y+h+43,'调整前',22,grey)
            pic.t(x+194,y+h+45,'%.2f'%vals[0],31,rust,'mb','rs')
            pic.t(x+313,y+h+43,'调整后',22,grey)
            pic.t(x+552,y+h+45,'%.2f'%vals[1],31,teal,'mb','rs')
    pic.t(62,1324,'读图时看弧顶和两端。靠近门槛的弧线逐渐变直，前后轮拱分别拟合。',26,ink,'b')
    pic.foot('每幅对照固定相机和采样方向，仅比较可辨区间。沿参考轮廓法向测距，蓝线由三种车色明暗梯度提取。未测或被遮挡的区间不描边。',
             '参考图 © Tesla   /   Model Y Performance   ·   Design Studio   /   这些视图参与了拟合，误差描述图像配准精度。')
    pic.save(path,sm)
if __name__=='__main__':draw(*sys.argv[1:])
