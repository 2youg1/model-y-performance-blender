"""Silver / 34 seconds. Original stereo score, deterministic synthesis, 48 kHz.
Run with a WAV output path. No samples, libraries or licensed stems needed.
"""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
import sys
SR=48000
rng=np.random.default_rng(1214)
mix=np.zeros((34*SR,2),float)
sends=mix.copy()
tau=2*np.pi
def Hz(n):return 440*2**((n-69)/12)
def time(d):return np.arange(round(d*SR))/SR
def env(t,att,rel):
    return np.minimum(1.,t/att)**1.33*np.minimum(1.,(t[-1]-t)/rel)**1.33
def play(at,x,gain,pan=0.,send=.15):
    k=int(round(at*SR));start=max(0,-k);k=max(0,k)
    x=x[start:start+len(mix)-k]
    if not len(x):return
    m=np.column_stack([x,x])*np.sqrt([.5-.5*pan,.5+.5*pan])*gain
    mix[k:k+len(x)]+=m
    sends[k:k+len(x)]+=m*send
def noise(t,lo,hi):
    y=signal.sosfilt(signal.butter(2,[lo,hi],btype='band',fs=SR,output='sos'),rng.normal(size=len(t)))
    return y/np.std(y)
def keys(s,n,amp,pan):
    t=time(3.74);p=tau*t*Hz(n)
    phase=.065*np.sin(t*11.3)+.45*np.sin(2.01*p)*np.exp(-t*15)
    y=(np.sin(p+phase)+.36*np.sin(2.005*p+phase)*np.exp(-t*2.8)
       +.19*np.sin(p*3.007+1.3)*np.exp(-t*5)+.073*np.sin(5.106*p)*np.exp(-t*8))
    y+=.042*noise(t,420,3350)*np.exp(-t*53)
    play(s,y*env(t,.004,.93)*np.exp(-t*1.38),amp,pan,.66)
def swell(start,d,numbers,g):
    t=time(d+1.33)
    for i,n in enumerate(numbers):
        f=Hz(n)
        env0=env(t,min(.9,d*.32),1.5)*(.85+.15*np.sin(2.7*t+i))
        for sign in (-1,1):
            p=tau*f*t*(1+sign*(.0017+i*.00036))+rng.random()*tau+.061*np.sin(3.59*t+i)
            y=np.sin(p)+.12*np.sin(2*p)+.077*np.sin(3*p+t*.89)
            play(start-.41,y*env0,g/(1+i*.27),sign*.74,.31)
def low(at,d,n,g):
    t=time(d);p=tau*Hz(n)*t+.14*np.sin(8*t)
    y=np.sin(p)+(.32+.31*np.exp(-t*2.9))*np.sin(2*p)+.21*np.sin(3*p)+.09*np.sin(4*p)
    play(at,np.tanh(.89*y)*env(t,.057,.5)*(.77+.23*np.cos(4*np.pi*t)),g,0,.016)
def beat(s,n,g):
    t=time(.774);p=tau*(Hz(n)*t+1.9*(1.-np.exp(-t*57.)))
    y=(np.sin(p)+.17*np.sin(2*p)+.12*np.sin(3*p))*np.exp(-t*6.4)
    play(s,y*env(t,.003,.14),g,0,.05)
def tick(s,g,pan,lo,hi):
    t=time(.32)
    play(s,noise(t,lo,hi)*np.exp(-t*43)*env(t,.002,.1),g,pan,.47)
def whoosh(s,g,scale):
    for ch in (-1,1):
        t=time(2.1*scale)
        x=t/scale-1.13
        front=np.exp(-abs(x*2.76)**1.414)
        air=noise(t,1070,6400)*.117+noise(t,175,754)*.42+noise(t,70,231)
        play(s-1.13*scale+ch*.056,air*front*env(t,.4,.42),g,ch*.74,.27)
# Low strings and restrained sub-bass. Cadences fall on the two full-car reveals.
for s,d,root,notes,g in [
    (0,4,26,[50,57,64,65],.055),(4,3,26,[50,57,60,64],.074),
    (7,2,29,[53,57,60,67],.062),(9,4,34,[53,57,62,65],.066),
    (13,4,33,[52,55,60,64],.062),(17,2,29,[53,57,60,67],.047),
    (19,3,36,[52,55,62,64],.05),(22,4,26,[50,57,64,65],.075),
    (26,2,34,[53,57,62,67],.079),(28,2,36,[52,55,62,67],.074),
    (30,4,26,[50,57,64,69],.08)]:
    swell(s,d,notes,g)
    low(s,d,root,.29 if s in [4,22,30] else (.087 if s<4 or s==17 else .196))
for t,n in [(4,38),(9,34),(13,33),(19,36),(22,38),(26,34),(28,36),(30,38)]:
    beat(t,n,.39 if t in (4,9,22,30) else .301)
for t,n in [(5,38),(5.75,38),(7,41),(8.5,41),(10,34),(10.75,34),(11.5,34),(12.5,34),
            (14,33),(15,33),(15.75,33),(20,36),(21.5,36),(23,38),(23.75,38),(24.5,38),
            (25.5,38),(27,34),(27.75,34),(28.75,36),(29.5,36)]:
    beat(t,n,.18)
for t,g,r in [(.72,.031,.57),(4,.053,1.36),(9,.047,.65),(13,.038,1),(17,.022,.6),
              (19,.019,.76),(22,.043,.84),(26,.034,.57),(30,.058,1.17)]:
    whoosh(t,g,r)
for i in [4,6,9,11,13,15,22,24,26,28]:
    tick(i+.5,.017,.32,2500,7300)
    tick(i+1.,.03,-.15,874,3209)
    tick(i+1.017,.013,.1,2855,6724)
    tick(i+1.625,.014,-.49,3782,8101)
tick(.45,.085,-.24,1608,6370);tick(.489,.029,.3,910,4250)
for i,(t,n,g) in enumerate([
    (.68,76,.117),(1.45,69,.096),(2.43,74,.091),(3.7,57,.057),(4,62,.18),(4.75,69,.116),
    (5.5,76,.081),(6.25,72,.088),(7,65,.143),(7.75,67,.113),(8.5,60,.079),
    (9,58,.142),(9.75,65,.117),(10.5,69,.114),(11,74,.086),(12.25,72,.094),
    (13,64,.126),(13.75,67,.109),(14.5,72,.084),(15,76,.068),(16,74,.073),
    (17,65,.11),(18.25,69,.112),(19,67,.11),(19.5,62,.088),(20.5,64,.101),(21.25,55,.085),
    (22,62,.161),(22.75,69,.11),(23.5,76,.085),(24.25,77,.078),(25,81,.057),(25.5,76,.064),
    (26,65,.165),(26.75,69,.128),(27.5,74,.118),(28,67,.13),(28.75,72,.113),(29.25,76,.087),
    (30,50,.173),(30.06,62,.158),(30.75,69,.114),(31.5,76,.103),(32,74,.108)]):
    keys(t,n,g,.29*np.sin(i*1.77))
# Decorrelated early reflections and a damped stereo tail.
for ch in range(2):
    t=time(2.27)
    ir=noise(t,231,5210)*np.exp(-t*2.84)*env(t,.083,.4)
    ir[:int(.032*SR)]=0;ir/=np.linalg.norm(ir)
    for dt,g in [(.064,.32),(.127,.29),(.375,.33),(.75,.17)]:
        ir[round((dt+.005*ch)*SR)]+=g
    mix[:,ch]+=.82*signal.fftconvolve(sends[:,ch],ir)[:len(mix)]
mix=signal.sosfilt(signal.butter(2,26,fs=SR,btype='high',output='sos'),mix,axis=0)
mix=np.tanh(1.71*mix)*env(time(34),.32,1.44)[:,None]
mix*=.845/np.max(np.abs(mix))
wavfile.write(str(Path(sys.argv[1])),SR,np.int16(np.round(mix*32767)))
