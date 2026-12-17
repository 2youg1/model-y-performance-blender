"""Two aligned comparisons of the painted returns underneath the lenses."""
from board import *
import sys
def make(files,out,thumb=None):
    p=Panel(1800,1360)
    p.heading('08','LENS   /   RETURN','灯罩和漆面相接的地方','前后各一组同机位局部。先看灯的轮廓，再看灯罩下沿、分件缝和钣金交汇处的亮暗变化。')
    for j,t in enumerate(('A    参考照片','B    修整前','C    修整后')):
        x=62+565*j;p.t(x,260,t,29,(ink,rust,teal)[j],'b')
        p.im(x,287,rgb(files[j]).crop((0,0,809,270)),(545,182))
        p.im(x,638,rgb(files[j+3]),(545,347))
    p.t(62,523,'后灯',27,ink,'b')
    p.t(198,523,'外端烟色灯罩顺着侧围收口，原先漏出的亮条收窄。',26)
    p.t(198,573,'实拍灯罩内的竖向反光更清楚。当前模型仍需更细的内部饰片与更高的透射采样。',24,grey)
    p.t(62,1041,'前灯',27,ink,'b')
    p.t(198,1041,'日行灯下沿减薄，弧线顺着前盖向内收，外角与翼子板衔接。',26)
    p.t(198,1090,'实拍中黑色透镜和进气口附近的高光更丰富。画面中的草地偏色来自环境反射。',24,grey)
    p.t(62,1195,'同一组的 B 和 C 共用镜头与光照。A 的拍摄环境和曝光不同，只比较造型和相邻部件的位置。',26,teal,'b')
    p.foot('实拍局部 © Henry Man  /  The Connected    ·    2026 Tesla Model Y Performance review','模型开发对照   /   Cycles   ·   同组等比例裁切。参考图片仅作内部造型研究，未用于车辆贴图或影片。')
    p.save(out,thumb)
if __name__=='__main__':make(sys.argv[1:7],*sys.argv[7:])
