"""A physical crease projected onto Tesla's side elevation, with magnified residuals."""
from board import *
import sys
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import UnivariateSpline
def split(x):
    return np.split(np.arange(len(x)),np.flatnonzero(np.diff(x)>4.)+1)
def curve(p,xx,yy,col,wg):
    for sel in split(xx):
        if len(sel)<3:continue
        x=xx[sel];y=yy[sel];f=UnivariateSpline(x,y,s=.033*len(x))
        ps=list(zip(x,f(x)))
        p.d.line(ps,col,width=wg,joint='curve')
        for a,b in [ps[0],ps[-1]]:p.d.ellipse((a-wg*.5,b-wg*.5,a+wg*.5,b+wg*.5),fill=col)
def draw(infile,old,now,target,sm=None,j=1):
    name=['下部折线','车门腰线','上肩线'][j]
    img=rgb(infile)
    early=old==now
    dat0=dict(np.load(old));dat=dict(np.load(now));l='line1'+str(j)
    x3,x,y,err=dat[l].T
    *_,prior=dat0[l].T
    yr=gaussian_filter1d(y,1.27)
    p=Panel(1792,1420)
    c0='#0752BF';c1='#D54F1E';c2='#007F70'
    p.heading('02'+('A' if j==1 else 'B'),'SIDE   /   LINE','侧视描线   ·   '+name,
              '沿同一横坐标比较两条线的高度。第一张保留原比例，下方单独放大模型相对参考线的垂直偏差。')
    y0=240;h=651;w=1668;left=62
    m=w/1180.
    # No local image warp. The only displacement amplification is on the chart below the crop.
    im=img.crop((0,15,1180,476));p.im(left,y0,im,(w,h))
    ypix=lambda y:y0+(y-15.)*h/461.
    xpix=lambda x:left+m*x
    xp=xpix(x)
    curve(p,xp,ypix(y),c0,13)
    curve(p,xp,ypix(y+err),c1 if early else c2,6)
    for k,num in zip([.082,.575,.94],['1','2','3']):
        i=round(len(x)*k);xx=xp[i];top=ypix(min(y[i],y[i]+err[i]))-30;bt=ypix(max(y[i],y[i]+err[i]))+29
        p.line(xx,top-36,xx,top+9,fill=white,w=3)
        p.d.ellipse((xx-19,top-68,xx+19,top-30),ink)
        p.t(xx,top-42,num,20,white,'mb','ms')
    p.rect(left+24,y0+18,330,84,white)
    for z,tx,col in [(0,'原厂图中可辨的折线',c0),(1,'调整前的网格投影' if early else '调整后的网格投影',c1 if early else c2)]:
        yy=y0+51+36*z
        p.rect(left+44,yy-13,44,7,col);p.t(left+102,yy,tx,22,ink,'b')
    p.t(62,948,'垂直偏差   /   原图像素',30,ink,'b')
    p.t(1730,947,'负值表示模型偏高，正值表示偏低',23,grey,'','rs')
    # Baseline is the measured crease at each x. Equal-to-image scale is m.
    scale=16 if j==1 else 34
    lower=1178 if j==1 else 1160
    marks=([-8,-4,0,4] if j==1 else [-4,-2,0,2])
    lft,right=137,1220
    xp=lft+(x-x.min())/(x.max()-x.min())*(right-lft)
    for k in marks:
        yy=lower+k*scale
        p.line(lft,yy,right,yy,fill=c0 if k==0 else seam,w=4 if k==0 else 2)
        p.t(lft-15,yy+7,str(k) if k<=0 else '+'+str(k),21,grey,'m','rs')
    for k,num in zip([.082,.575,.94],['1','2','3']):
        i=round(len(x)*k);xx=xp[i];yy=lower+(err if early else prior)[i]*scale
        p.line(xx,1000,xx,1262,fill=seam,w=1)
        p.d.ellipse((xx-16,977,xx+16,1009),ink);p.t(xx,1000,num,19,white,'mb','ms')
    curve(p,xp,lower+prior*scale,c1,7 if early else 5)
    if not early:curve(p,xp,lower+err*scale,c2,8)
    p.t(lft,1295,'前门',21,grey);p.t(right,1295,'后门',21,grey,'','rs')
    p.t(1284,1014,'平均绝对误差',22,ink,'b')
    for n,tx in enumerate(['侧面','前斜侧','后斜侧']):
        key='line'+str([1,0,2][n])+str(j);yy=1107+66*n
        p.t(1284,yy,tx,24,grey)
        for f,xx,col in [(dat0,1556,c1)] + ([] if early else [(dat,1720,c2)]):
            nowval=np.mean(abs(f[key][:,3]))
            p.t(xx,yy,'%.2f'%nowval,30,col,'mb','rs')
    p.t(1556,1055,'调整前',22,c1,'b','rs')
    if not early:p.t(1720,1055,'调整后',22,c2,'b','rs')
    p.foot('测量仅覆盖能稳定观察到折线的区间。由原厂四种车色视图的亮度梯度提取，模型取对应棱线的几何投影。相机为估算值。',
           '原厂参考 © Tesla   /   Model Y Performance   ·   Design Studio   ·   Quicksilver   ·   STUD_SIDE    |    下图纵轴每 1 px 偏差绘制为 '+str(scale)+' px。')
    p.save(target,sm)
if __name__=='__main__':draw(*sys.argv[1:6],j=int(sys.argv[6]) if len(sys.argv)>6 else 1)
