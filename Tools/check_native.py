"""Check native source/depth sizes, shot boundaries and every output timestamp.
Usage: python Tools/check_native.py FrameCache _work/Film
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
import numpy as np
import OpenEXR
from PIL import Image
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Source/Cinema'))
from sample import plan, STRIDES
from dolly import shots

def check(cache,film):
    target=(1920,1080)
    data={'native_size':list(target),'fps':24,'duration_s':34,'frames':816,
          'shots':[],'stream_info':{}}
    sources=[]
    for shot in shots:
        keys=plan()[shot.id]
        assert (keys[0],keys[-1])==(shot.first,shot.last)
        step=STRIDES[shot.id]
        assert max(np.diff(keys))<=step
        data['shots'].append({'id':shot.id,'first':shot.first,'last':shot.last,
                              'max_inbetweens':step-1,'rendered':keys})
        for k in keys:
            sources.append(k)
            with Image.open(cache/f'{k}.png') as im:
                assert im.size==target and im.mode in ('RGBA','RGB'),k
                im.verify()
            with OpenEXR.File(str(cache/f'{k}.exr')) as f:
                z=f.channels()['RGB'].pixels[:,:,0]
                assert z.shape==target[::-1] and z.dtype==np.float32,k
                assert np.isfinite(z).all() and (z>0).all(),k
    assert len(sources)==len(set(sources))
    assert set(sources)=={int(f.stem) for f in cache.glob('*.exr') if f.stem.isdigit()}
    for name,n in [('Quicksilver_Demo',816),('Hero',96),('Cabin',120)]:
        fn=film/(name+'.mp4')
        raw=subprocess.check_output(['ffprobe','-v','error','-of','json','-select_streams','v:0','-show_entries',
            'stream=width,height,nb_frames,codec_name,duration,avg_frame_rate,color_space:frame=best_effort_timestamp_time',str(fn)])
        report=json.loads(raw)
        info=report['streams'][0]
        assert int(info['nb_frames'])==n and (info['width'],info['height'])==target
        assert info['avg_frame_rate']=='24/1' and abs(float(info['duration'])-n/24)<.001
        timestamps=[float(f['best_effort_timestamp_time']) for f in report['frames']]
        assert len(timestamps)==n and np.allclose(timestamps,np.arange(n)/24,rtol=0,atol=1.e-6)
        print(fn.name,info,flush=True)
        info['sha256']=hashlib.sha256(fn.read_bytes()).hexdigest()
        data['stream_info'][name]=info
    data.update(rendered=len(sources),interpolated=816-len(sources))
    (film/'Native.json').write_text(json.dumps(data,indent=2)+'\n')
    print('Validated',len(sources),'native image pairs and all video timestamps')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    p.add_argument('film',type=Path)
    a=p.parse_args()
    check(a.cache,a.film)
