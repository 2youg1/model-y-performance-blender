"""Render a native-size preview, two synchronized excerpts and contact sheet.
Each cached clip is keyed by its actual source frames and renderer code.
"""
from pathlib import Path
import argparse,hashlib,sys,shutil,subprocess
root=Path(__file__).resolve().parents[1]
src=root/'Source'/'Cinema'
sys.path.insert(0,str(src))
from preview import render,shots,anchors
from sample import plan
from contact import make

def digest(paths):
    h=hashlib.sha256()
    for p in paths:
        h.update(p.name.encode())
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()[:20]

def segment(folder,shot,cache):
    keys=anchors(folder,shot)
    if keys!=plan()[shot.id]:raise ValueError(f'Incomplete or unexpected shot {shot.id} in {folder}')
    a=[src/i for i in ('preview.py','reproject.cpp','dolly.py','through.py')]
    a.extend(folder/f'{k}.{t}' for k in keys for t in ['png','exr'])
    tag=digest(a)
    dest=cache/(shot.id+'-'+tag+'.mp4')
    if not dest.is_file():
        tmp=dest.with_suffix('.part.mp4')
        render(folder,tmp,None,shot.first,shot.last)
        tmp.replace(dest)
    return dest

def cut(folder,dest):
    folder=folder.resolve()
    dest=dest.resolve()
    dest.mkdir(parents=True,exist_ok=True)
    cache=folder/'clips'
    cache.mkdir(exist_ok=True)
    files={s.id:segment(folder,s,cache) for s in shots}
    print('Combining chapters...',flush=True)
    score=root/'Film'/'Score.wav'
    if (dest/'Score.wav')!=score:shutil.copy2(score,dest/'Score.wav')
    for name,start,duration in [('Quicksilver_Demo',0,34),('Cabin',17,5),('Hero',30,4)]:
        chosen=[files[s.id] for s in shots if start*24<s.first<=(start+duration)*24]
        order=cache/(name+'.txt')
        order.write_text(''.join(f"file '{p.name}'\n" for p in chosen))
        temp=dest/(name+'.part.mp4')
        cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','concat','-safe','1','-i',str(order),
            '-ss',str(start),'-t',str(duration),'-i',str(score),'-map','0:v','-map','1:a','-c:v','copy']
        if start:cmd+=['-af',f'afade=t=in:st=0:d=0.08,afade=t=out:st={duration-.18}:d=0.18']
        subprocess.run(cmd+['-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata',
            'title=Quicksilver / Model Y Performance','-metadata','comment=Cycles / Native resolution with depth interpolation',
            str(temp)],check=True)
        temp.replace(dest/(name+'.mp4'))
    make(folder,dest/'Contact.jpg')
    subprocess.run([sys.executable,str(root/'Tools'/'check_video.py'),str(dest/'Quicksilver_Demo.mp4')],check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    p.add_argument('dest',type=Path)
    a=p.parse_args()
    cut(a.cache,a.dest)
