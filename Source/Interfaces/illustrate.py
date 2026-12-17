"""Independent, static Chinese-language display artwork for the cabin mesh.
No screenshots, map tiles or third-party UI resources. Requires the Blender
showroom render, Pillow, NumPy and a local Noto Sans CJK typeface to regenerate.
"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import numpy as np,os,math
from functools import lru_cache
root=Path(__file__).resolve().parent
folder=Path(os.getenv('PROOFDIR',str(root.parents[1]/'_work')))
font=os.getenv('FONT_DIR','/usr/share/fonts/opentype/noto')
S=2
def page(w,h,col):
    global im,pen
    im=Image.new('RGB',(w*S,h*S),col);pen=ImageDraw.Draw(im)
def sc(p):return tuple(round(x*S) for x in p)
def box(x,y,w,h,colour,rad=0,line=None,b=1.5):
    pen.rounded_rectangle(sc((x,y,x+w,y+h)),radius=round(rad*S),fill=colour,outline=line,width=max(1,round(S*b)))
def disc(x,y,r,col,l=None,b=1.5):
    pen.ellipse(sc((x-r,y-r,x+r,y+r)),fill=col,outline=l,width=max(1,round(S*b)))
def path(ps,colour,width=2.,closed=False):
    ps=[sc(p) for p in ps];pen.line(ps+ps[:1] if closed else ps,fill=colour,width=round(width*S),joint='curve')
def polygon(ps,col):pen.polygon([sc(p) for p in ps],fill=col)
@lru_cache(None)
def face(p,b):return ImageFont.truetype(str(Path(font)/('NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc')),round(p*S),2)
def text(x,y,txt,p,col,b=False,align='mm'):
    pen.text(sc((x,y)),txt,fill=col,font=face(p,b),anchor=align)
def arc(x,y,r,a,b,col,t=2.5):
    pen.arc(sc((x-r,y-r,x+r,y+r)),a,b,col,round(t*S))
def wave(x,y,col,w=1.):
    for i in range(3):
        p=[(x+(i-1)*9*w+math.sin(k*math.pi/14.)*2*w,y+(k-14)*w) for k in range(28)]
        path(p,col,2.75*w)
def seat(x,y,col,w=1.):
    p=[(-15,-18),(-11,11),(-5,16),(18,16)]
    path([(x+a*w,y+b*w) for a,b in p],col,5*w)
    wave(x+4*w,y-6*w,col,.69*w)
def fan(x,y,w,col):
    for j in range(5):
        t=math.pi*.4*j
        m=math.cos(t);n=math.sin(t)
        p=[(-3,2),(-7,10),(-7,14),(-4,18),(0,19),(3,19),(5,14),(1,3)]
        polygon([(x+w*(a*m-b*n),y+w*(a*n+b*m)) for a,b in p],col)
    disc(x,y,3*w,col)
def dock(y,offset=0):
    fg='#ebedef';muted='#88929e'
    box(0,y,1600,126,'#09090b')
    x=65
    path([(x-22,y+59),(x-22,y+50),(x-16,y+42),(x-13,y+35),(x+13,y+35),(x+16,y+42),(x+22,y+50),(x+22,y+64),(x-22,y+64)],fg,3)
    path([(x-17,y+48),(x+17,y+48)],fg,3)
    for i in [-1,1]:disc(x+i*14,y+56,2.8,fg)
    for xx in [224,1373]:
        text(xx,y+53,'21.0°',36,fg,True)
        text(xx-68,y+50,'‹',32,muted);text(xx+62,y+50,'›',32,muted)
    for xx in [342,1257]:seat(xx,y+51,fg)
    fan(439,y+51,.94,fg)
    for j,c in enumerate(['#457be5','#54b686','#a3aebc','#fffaf0','#717882','#e84e51','#696f7b']):
        x=536+j*87
        if j==3:
            for a in [-1,0,1]:disc(x+a*11,y+51,3.35,fg)
            continue
        disc(x,y+51,20,c)
        if j==0:
            arc(x,y+51,10,34,332,'white',4);disc(x+9,y+50,3.,'white')
            box(x-11,y+69,22,3,'#337ce8',1)
        if j==1:path([(x-8,y+42),(x-4,y+51),(x+2,y+56),(x+9,y+59)],fg,6)
        if j==2:polygon([(x-10,y+59),(x,y+38),(x+10,y+59),(x,y+54)],'#293040')
        if j==4:
            box(x-14,y+44,28,15,'#15181b',4);disc(x,y+51,6,'#4379a3','#bbc6da',1)
        if j==5:polygon([(x-6,y+41),(x-6,y+61),(x+11,y+51)],'white')
        if j==6:
            path([(x-11,y+46),(x+9,y+43),(x+9,y+53)],fg,3)
            disc(x+5,y+56,4.,fg)
    path([(1487,y+47),(1493,y+47),(1503,y+39),(1503,y+63),(1493,y+55),(1487,y+55)],fg,2,True)
    arc(1503,y+51,8,-65,65,fg,2);arc(1503,y+51,15,-65,65,fg,2)
    text(1547,y+51,'›',35,fg)
def card(x,y,w,h):
    a=Image.new('L',im.size);ImageDraw.Draw(a).rounded_rectangle(sc((x,y+4,x+w,y+h+3)),radius=22*S,fill=41)
    im.paste((45,51,64),(0,0,*im.size),a.filter(ImageFilter.GaussianBlur(9*S)))
    box(x,y,w,h,'#fafbfc',21)
def home():
    page(1600,990,'#eff1f3')
    fg='#21252a';muted='#73787f';blue='#2d72db'
    for y in range(887):
        k=y/888;g=round(235+14*math.exp(-((k-.25)/.46)**2)-14*math.exp(-((k-.66)/.18)**2))
        path([(0,y),(1601,y)],(g,g+1,g+3),1.5)
    for i,c in enumerate('PRND'):text(66+i*33,47,c,(29 if i==0 else 21),fg if i==0 else '#a1a8b0',i==0)
    box(223,39,40,19,None,4,muted,2.6);box(227,43,28,11,'#6bae79',1.6);box(265.3,44,3,9,muted,1.5)
    text(279,46,'82%',20,muted,False,'lm')
    text(800,47,'气温  23°C      09:41',21,fg)
    for x in [1298,1300]:arc(x,50,12,97,325,muted,2.1)
    path([(1292,52),(1308,45),(1297,38),(1297,63),(1308,55),(1292,45)],muted,1.8)
    for i in range(4):box(1366+i*7,57-(i+1)*5,4,(i+1)*5,muted,1)
    disc(1528,47,20,'#606977');disc(1528,40,7,'#f6f7f8');arc(1528,59,11,187,353,'#f6f7f8',5)
    text(1501,45,'驾驶员',20,fg,False,'rm')
    # Transparent graphic produced by showroom.py from this project's car.
    car=Image.open(folder/'park.png').convert('RGBA')
    car=car.crop(car.getchannel('A').getbbox())
    scale=min(884./car.width,438./car.height)
    car=car.resize((round(car.width*scale*S),round(car.height*scale*S)),Image.Resampling.LANCZOS)
    x=(im.width-car.width)//2;y=648*S-car.height
    m=Image.new('L',im.size)
    ImageDraw.Draw(m).ellipse(sc((442,518,1210,632)),fill=116)
    im.paste((69,70,78),(0,0,*im.size),m.filter(ImageFilter.GaussianBlur(22*S)))
    im.paste(car,(x,y),car)
    for a,b,t in [(359,264,'后备厢'),(1224,394,'前备厢')]:
        text(a,b-30,'打开',22,fg,True);text(a,b-5,t,17,muted);path([(a,b+14),(a,b+44)],'#9a9ea2',1.7)
    arc(800,171,10,179,360,muted,3)
    box(787,169,26,18,muted,3.)
    card(322,679,444,161)
    disc(365,718,10,None,muted,3);path([(373,726),(380,733)],muted,3)
    text(400,717,'导航',23,muted,False,'lm')
    path([(343,754),(749,754)],'#d4d8dc',1.1)
    polygon([(350,791),(363,780),(376,791),(376,804),(350,804)],muted)
    text(392,790,'家',21,fg,False,'lm')
    box(551,783,28,22,muted,3);box(560,779,11,6,None,2,muted,2)
    text(595,790,'公司',21,fg,False,'lm')
    card(790,679,488,161)
    box(811,703,93,94,'#343944',10)
    for j in range(19):
        theta=math.pi*2*j/19
        path([(858+12*math.cos(theta),750+12*math.sin(theta)),(858+35*math.cos(theta),750+35*math.sin(theta))],'#f8ddbf',2.7)
    text(927,720,'Quicksilver',24,fg,True,'lm');text(927,759,'蓝牙音频',18,muted,False,'lm')
    polygon([(1140,732),(1140,755),(1158,743)],fg)
    polygon([(1211,732),(1211,755),(1229,743)],fg);path([(1229,731),(1229,755)],fg,3.2)
    path([(817,812),(1253,812)],'#d5d9dc',3)
    path([(817,812),(977,812)],'#555a63',4.5);disc(977,812,4.4,fg)
    dock(888)
    im.save(root/'Park.png',compress_level=9)
def rear():
    page(1600,913,'#171b21')
    fg='#f6f7f8'
    for y in range(808):
        f=math.exp(-((y-264)/209.)**2)
        path([(0,y),(1600,y)],(int(25+9*f),int(27+12*f),int(32+18*f)),1.7)
    text(80,66,'后排空调',32,fg,True,'lm');text(1528,68,'09:41',24,'#d7d9de',False,'rm')
    text(800,218,'21.0°',104,fg)
    text(583,219,'‹',79,'#5594de');text(1016,219,'›',79,'#e9a388')
    for s in [-1,1]:
        for k in range(21):
            x0=800+s*(81+k*11)
            for i in range(22):
                t=i/22;f=(1.-t)**1.37*(.43+.57*math.sin(k/20*math.pi))
                c=(int(34+100*f),int(39+135*f),int(50+155*f))
                def pos(u):return x0+s*u*(103+k*4.75),388+131.*u+85*math.sin(u*math.pi*.78)+abs(u)*k*2
                path([pos(t),pos(t+1./22)],c,3.66)
        box(800+s*200-170,358,340,33,'#0c0e13',13,'#6b7583',2.4)
        box(800+s*200-158,370,316,3,'#778398',1.)
        seat(800+s*590,653,fg,1.85)
    fan(617,662,1.55,fg)
    for j in range(7):box(679+39*j,650,31,17,'#83bafa' if j<3 else '#636d79',6.5)
    text(1024,656,'自动',26,fg)
    dock(811)
    im.save(root/'Rear.png',compress_level=9)
if __name__=='__main__':home();rear()
