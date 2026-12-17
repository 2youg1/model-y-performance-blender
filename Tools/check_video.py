"""Verify the screening MP4 and decode each frame, including both sides of cuts."""
from pathlib import Path
import subprocess,json,sys
import cv2 as cv
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Source'/'Cinema'))
from dolly import shots
cv.setNumThreads(1)
video=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Film'/'Quicksilver_Demo.mp4'
def run(args):
    return subprocess.check_output(args)
data=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,a=data['streams']
print(video.name,v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],a['codec_name'],a['sample_rate'],a['channels'],data['format']['duration'])
assert v['avg_frame_rate']=='24/1' and abs(float(v['duration'])-34.)<.001
assert int(a['channels'])==2 and abs(float(a['duration'])-34.)<.025
pts=run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',str(video)])
times=[float(x.split(',')[0]) for x in pts.decode().splitlines() if x and x[0].isdigit()]
assert len(times)==816 and np.allclose(np.array(times),np.arange(816)/24,atol=.00001)
c=cv.VideoCapture(str(video))
screens=[]
for k in range(816):
    ok,f=c.read()
    assert ok and f.shape[:2]==(v['height'],v['width']),k+1
    screens.append(cv.resize(f,(208,87),interpolation=cv.INTER_AREA))
assert not c.read()[0]
c.release()
x=np.array(screens,dtype=np.float32)
for s in shots:
    q=x[s.first-1:s.last]
    delta=np.mean(np.abs(np.diff(q,axis=0)),axis=(1,2,3))
    print(s.id,'frames',len(q),'mean luma proxy %.2f'%q.mean(),'frame delta min/median/max',np.percentile(delta,[0,50,100]).round(3))
    assert np.median(delta)>.05,s.id
    assert q[8:].mean(axis=(1,2,3)).min()>1.,s.id
audio=run(['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:a','-f','f32le','-'])
a=np.frombuffer(audio,dtype='<f4').reshape((-1,2))
print('audio peaks',abs(a).max(axis=0),'RMS',np.sqrt(np.mean(a*a,axis=0)))
assert .01<np.max(np.abs(a))<1.0 and len(a)>=34*48000-1
print('Verified 816 frames and stereo audio.')

# A repeated entire frame is not expected here, including the lit final hold.
# The eight strongest visual transitions must be the eight editorial cuts.
change=np.mean(np.abs(np.diff(x,axis=0)),axis=(1,2,3))
cuts=sorted((np.argsort(change)[-8:]+2).tolist())
assert cuts==[s.first for s in shots[1:]],cuts
assert np.all(change>0.),np.flatnonzero(change==0)+2
print('Cuts at frames',cuts)
if video.name=='Quicksilver_Demo.mp4':
    # Verify AV alignment against the actual stereo score, not just metadata.
    from scipy import signal
    def sound(path):
        raw=run(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:a','-f','f32le','-'])
        return np.frombuffer(raw,dtype='<f4').reshape(-1,2)
    wav=sound(video.with_name('Score.wav'))
    assert wav.shape==(34*48000,2)
    for name,start,end in [('Quicksilver_Demo',0,34),('Cabin',17,22),('Hero',30,34)]:
        path=video.with_name(name+'.mp4')
        if start:
            clip=cv.VideoCapture(str(path))
            assert abs(clip.get(cv.CAP_PROP_FPS)-24.)<.0001
            for i in range(start*24,end*24):
                ok,frame=clip.read()
                assert ok and frame.shape==(v['height'],v['width'],3)
                small=cv.resize(frame,(208,87),interpolation=cv.INTER_AREA)
                assert np.mean(abs(small-x[i]))<.1,(name,i)
            assert not clip.read()[0]
            clip.release()
        raw=sound(path) if start else a
        length=48000*(end-start)
        assert length<=len(raw)<length+1024
        peak=np.max(np.abs(signal.resample_poly(raw,4,1,axis=0)))
        assert peak<1.,(name,peak)
        offsets=[]
        for sec in range(end-start):
            # Omit the short independent fades on the excerpts.
            lo=sec*48000+4800;hi=lo+24000
            ref=wav[start*48000+lo:start*48000+hi].mean(axis=1)
            m=raw[lo:hi].mean(axis=1)
            corr=signal.correlate(m,ref,method='fft')
            offset=int(np.argmax(corr)+1-len(ref))
            offsets.append(offset)
            assert abs(offset)<=1 and corr.max()/np.sqrt(m.dot(m)*ref.dot(ref))>.94,(name,sec,offset)
        print(name,'max audio offset, samples',max(map(abs,offsets)),'true peak dBTP',round(float(20*np.log10(peak)),2))
