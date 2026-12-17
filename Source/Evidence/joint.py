"""Image-space comparison of the liftgate joint. Use native pixels throughout."""
from board import *
from darkwidth import analyse
import argparse
def draw(a,b,c,path,preview=None,suffix=None,second=False):
    cams=(720,574,172,342) if second else (1192,526,168,518)
    x0,y0,w,h=cams
    if second:
        bands=[(696,764),(811,833),(841,880),(882,906)]
    else:
        bands=[(719,793),(798,826),(866,941),(952,1035)]
    ims=[]
    for image in [a,b,c]:
        im=rgb(image)
        if im.width==1920:im=im.crop((x0,y0,x0+w,y0+h))
        if im.width==936:im=im.crop((392,0,560,518))
        assert im.size==(w,h),im.size
        ims.append(im)
    data=[analyse(np.array(im)[:,:,::-1],x0,y0,second) for im in ims]
    def get(frame,j):
        i,k=bands[j]
        return frame[(frame[:,0]>=i)&(frame[:,0]<=k)]
    def score(k):
        ref=data[0];same=np.intersect1d(ref[:,0],k[:,0])
        return np.mean(abs(ref[np.isin(ref[:,0],same),1:3]-k[np.isin(k[:,0],same),1:3]),0)
    pg=Panel(1780,1380)
    pg.heading('01B' if second else '01A','JOINT   /   '+('VIEW 02' if second else 'VIEW 01'),'后备厢盖接缝   ·   '+('退后看折线' if second else '折线两侧的开口与转角'),
        '三列共用同一裁切框。旧版和新版采用相同的机位、快银材质、曝光与环境光。' if not suffix else suffix)
    colors=[ink,rust,teal]
    names=['实拍','旧版','新版']
    x=62
    col=364
    y=285;imw=350
    if second: imw=350
    for j,im in enumerate(ims):
        xx=x+col*j
        pg.t(xx,257,('A     ' if j==0 else 'B     ' if j==1 else 'C     ')+names[j],27,colors[j],'b')
        if not second: box=(20,170,139,486)
        else:box=(20,56,142,341)
        ih=round(imw*(box[3]-box[1])/(box[2]-box[0]))
        pg.im(xx,y,im.crop(box),(imw,ih))
        for n,(z,z1) in enumerate(bands):
            yy=y+round((.5*(z+z1)-y0-box[1])*imw/(box[2]-box[0]))
            if yy<y+26 or yy>y+ih-22:continue
            pg.rect(xx,yy-16,43,31,ink)
            pg.t(xx+8,yy+7,'%02d'%(n+1),18,white,'mb')
            pg.rect(xx+43,yy-1,33,2,ink)
    x=1190;end=1718
    pg.t(x,257,'可见缝宽',28,ink,'b')
    pg.t(end,257,'原图像素',21,grey,'','rs')
    for j,tx in enumerate(['区间']+names):pg.t(x+[0,193,341,490][j],321,tx,22,grey if j==0 else colors[j-1],'b','ls' if j==0 else 'rs')
    for k,(lo,hi) in enumerate(bands):
        yy=389+k*66
        pg.line(x,yy-45,end,yy-45,fill=seam)
        pg.t(x,yy,'%02d'%(k+1),24,grey,'mb')
        for j,array in enumerate(data):
            pg.t(x+193+148*j,yy,'%.1f'%np.median(get(array,k)[:,2]),31,colors[j],'mb','rs')
    pg.line(x,615,end,615,fill=light)
    pg.t(x,668,'逐行平均绝对误差',26,ink,'b')
    for k,tx in enumerate(['中心位置','可见缝宽']):
        yy=726+53*k
        pg.t(x,yy,tx,22,grey)
        for j,tab in enumerate(data[1:]):
            pg.t(x+341+148*j,yy,'%.2f'%score(tab)[k],27,colors[j+1],'mb','rs')
    pg.t(x,868,'下段左边缘的亮度变化',26,ink,'b')
    pg.t(x,906,'取 03 区间中位数，邻近漆面为 100%',20,grey)
    # aligned edge profile
    l=x+69;r=end-16;top=943;btm=1156
    def X(v):return l+(r-l)*(v+1.)/11.
    def Y(v):return btm-(btm-top)*v/1.28
    for val in [0,.5,1.]:
        pg.line(l,Y(val),r,Y(val),fill=seam)
        pg.t(l-10,Y(val)+6,str(round(val*100)),18,grey,'m','rs')
    for val in [0,2,4,6,8,10]:
        pg.line(X(val),top,X(val),btm,fill=seam,w=1)
        pg.t(X(val),btm+26,str(val),19,grey,'m','ms')
    for j in [1,2,0]:
        tab=np.median(get(data[j],2)[:,6:79],0)
        dx=np.arange(-3.,15.01,.25)
        pp=[(X(a),Y(b)) for a,b in zip(dx,tab) if -1<=a<=10]
        pg.d.line(pp,colors[j],width=4,joint='curve')
    pg.t(end,1224,'从暗部边界向左的距离  /  px',21,grey,'','rs')
    pg.t(62,1256,('局部放大 %.2f 倍，'% (imw/(box[2]-box[0])))+('第二个机位另行标定。' if second else '统计范围包含画面上方未展示的区段。'),22,grey)
    pg.foot('各侧以相邻漆面亮度的一半为暗部边界。照片的天空、地面和相机处理与模拟不同，像素宽度不能直接换算成实车钣金间隙。',
            '实拍局部 © Henry Man  /  The Connected   ·   2026 Tesla Model Y Performance review     •     Cycles   /   Quicksilver   ·   参考机位匹配')
    pg.save(path,preview)
if __name__=='__main__':
    import sys
    draw(*sys.argv[1:6],second=len(sys.argv)>6)
