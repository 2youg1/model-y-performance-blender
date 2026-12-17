"""Compare projected panel centrelines on both native photo crops."""
from board import *
import sys
def score(p,q):
    seg=np.diff(q,axis=0);e=p[:,None]-q[None,:-1]
    f=np.clip(np.sum(e*seg,axis=2)/np.maximum(np.sum(seg**2,axis=1),1.e-8),0.,1.)
    distances=np.linalg.norm(e-f[:,:,None]*seg,axis=2).min(1)
    return distances
def wrap(folder,old,cur,savepath,preview=None):
    data={**np.load(cur),**np.load(old)}
    p=Panel(1824,1532)
    p.heading('G 03','CORNER  /  SECTION','同一条分件线，沿两侧后翼子板转过去','固定两台拟合相机，在各自的原始实拍上投影三维曲线。留意尾灯下的终点、拐弯的半径，以及向轮拱延伸时的斜率。')
    cols=[('初版分件线','#FF9F45'),('当前分件线','#11F7D4'),('实拍选点','#FFFFFF'),('槽口外缘','#FFE96E')]
    for j,(label,color) in enumerate(cols):
        x=[66,486,930,1364][j]
        p.rect(x,232,64,13,ink)
        if j==2:
            for xx in range(x+12,x+57,20):p.d.ellipse((xx-4,234,xx+4,242),fill=color)
        else:p.rect(x+1,235,62,7,color)
        p.t(x+85,248,label,25,ink,'b')
    for index,(file,code,crop,side) in enumerate([('car70.jpg','16',(662,406,1492,1050),'右后侧'),('car9.jpg','17',(93,149,923,793),'左后侧')]):
        x=62+index*870
        src=rgb(Path(folder)/file).crop(crop)
        dark=Image.blend(src,Image.new('RGB',src.size,'#0E172A'),.23)
        scale=3
        def line(taglist):
            a=dark.resize((src.width*scale,src.height*scale),Image.Resampling.BILINEAR)
            dr=ImageDraw.Draw(a)
            for tag in taglist:
                li=[tuple(xy) for xy in (data[['old','new','sam','lip'][tag]+code]-crop[:2])*scale]
                if tag==2:
                    for xx,yy in li:
                        r=scale*4.6
                        dr.ellipse((xx-r,yy-r,xx+r,yy+r),fill='#FFFFFF',outline='#084750',width=5)
                else:
                    for q,w in [('#192338',12), (cols[tag][1],8)]:
                        dr.line(li,fill=q,width=scale*w,joint='curve')
                        for xx,yy in (li[0],li[-1]):
                            r=w*scale*.5
                            dr.ellipse((xx-r,yy-r,xx+r,yy+r),fill=q)
            return a.resize(src.size,Image.Resampling.LANCZOS)
        p.t(x,316,side+'    /    '+['39','30'][index]+' mm',32,ink,'b')
        p.t(x+830,314,'A     实拍局部',23,grey,'b','rs')
        p.im(x,337,src.crop((0,0,830,390)))
        p.im(x,741,line([0,1,3,2]))
        p.rect(x+20,760,183,43,ink)
        p.t(x+35,790,'B     型面投影',22,white,'b')
        pts=data['sam'+code]
        errs=[score(pts,data[q+code]) for q in ['old','new']]
        print(code,np.round(errs,2))
        s='分件线中位偏差   %.1f  →  %.1f px'%(np.median(errs[0]),np.median(errs[1]))
        p.t(x,1421,s,25,teal,'b')
        p.t(x+830,1421,'11 个选点',21,grey,'','rs')
    p.foot('偏差按原图像素计算，取每个选点至折线的最近距离。描边为观察用的放大标记，宽度与车身实际缝宽无关。','照片 © Henry Man   /   The Connected, 2026 Tesla Model Y Performance Review     ·     实拍和相机姿态均用于拟合，数值包含选点和透视误差。')
    p.save(savepath,preview)
if __name__=='__main__':wrap(*sys.argv[1:])
