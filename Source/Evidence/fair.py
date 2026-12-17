"""Continuous-surface checks. Compare sections at equal heights."""
from board import *
import sys
def graph(old,new,oldfield,newfield,target,preview=None):
    op,cp=[np.load(f) for f in [old,new]]
    p=Panel(1840,1328)
    p.heading('G 04','FLOW   /   CURVATURE','从一条折线，看到一整片弧面','在同一台相机前，用等角间距的黑白光带照出面板转向。观察左侧分件线和右侧行李厢缝之间，白带怎样变宽、收窄。')
    v=[]
    for j,(title,src,data,c) in enumerate([('A     调整前',oldfield,op,rust),('B     调整后',newfield,cp,teal)]):
        x=62+j*872
        p.t(x,269,title,32,c,'b')
        p.t(x+844,267,'左后角   /   反射条纹',21,grey,'','rs')
        p.im(x,290,rgb(src).crop((145,166,989,472)))
        k=data['k'][:,4:-4]
        v.append(np.sum(abs(np.diff(k,axis=1)),axis=1))
    p.line(63,633,1777,633)
    p.t(62,696,'水平截面的曲率变化',33,ink,'b')
    p.t(62,741,'取距地 680 mm 处，沿车尾中心向左后翼子板读图。纵轴为曲率，单位 1/m。',21,grey)
    l,r,a,b=125,1100,792,1115
    X=lambda u:l+(r-l)*(u-633.)/392.
    Y=lambda k:b-(b-a)*k/7.
    for k in range(0,8):
        p.line(l,Y(k),r,Y(k),fill=light,w=2)
        p.t(l-20,Y(k)+6,str(k),19,grey,'m','rs')
    for j,u in enumerate([633.,731.,829.,927.,1025.]):
        p.line(X(u),a,X(u),b,fill=light,w=1)
        p.t(X(u),b+35,['车尾内侧','','转角中部','','车身侧面'][j],19,grey,'','ms')
    for arr,c in [(op,rust),(cp,teal)]:
        k=np.argmin(abs(arr['ht']-680.))
        x=X(arr['u'][4:-4]);y=Y(arr['k'][k,4:-4])
        p.d.line(list(zip(x,y)),fill=c,width=6,joint='curve')
    xl=1187;end=1778
    p.t(xl,696,'五个高度的曲率总变化量',30,ink,'b')
    for j,key in enumerate(['距地高度','调整前','调整后','变化']):
        p.t([xl,xl+302,xl+455,end][j],753,key,22,[grey,rust,teal,ink][j],'b','ls' if not j else 'rs')
    for i,h in enumerate(op['ht']):
        y=823+i*70
        p.line(xl,y-44,end,y-44,fill=light)
        p.t(xl,y,'%d mm'%h,22,grey,'m')
        for j,d in enumerate(v):
            p.t([xl+302,xl+455][j],y,'%.2f'%d[i],26,[rust,teal][j],'mb','rs')
        p.t(end,y,'%.0f%%'%(100*(v[1][i]/v[0][i]-1)),23,ink,'mb','rs')
    p.line(xl,1140,end,1140,fill=light)
    p.t(62,1200,'橙色曲线有多个急峰。青色曲线在弯道中段持续转向，随后逐渐舒展。下方槽口单独检查。',23,ink)
    p.foot('每条截面按同一组站位采样，对相邻位置的曲率差取绝对值再求和。数值反映曲率波动，不能直接当作与实车的误差。','上图用模型外板的网格法向计算反射方向，暂时隐藏灯具、黑饰件和轮组。下图在连续型面上求值，不含接缝圆角、饰板和槽口内壁。')
    p.save(target,preview)
if __name__=='__main__':graph(*sys.argv[1:])
