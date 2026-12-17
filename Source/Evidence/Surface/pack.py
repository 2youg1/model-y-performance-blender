"""Compile a network-independent viewer with embedded normal fields."""
from pathlib import Path
import base64,json,sys
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parent
def png(p):
    return 'data:image/png;base64,'+base64.b64encode(Path(p).read_bytes()).decode('ascii')
def compile(folder,path_a,path_b,out,keys,codec):
    before=np.load(path_a)
    after=np.load(path_b)
    doc={}
    for i,k in keys.items():
        _,cam,f,c=codec.pose(i)
        pair=[folder/(tag+'ref%d.png'%i) for tag in k]
        w,h=Image.open(pair[0]).size
        assert (w,h)==Image.open(pair[1]).size
        view=dict(W=w,H=h,R=cam.tolist(),fx=f/(1180 if i<3 else 1920),center=c.tolist(),A=png(pair[0]),B=png(pair[1]))
        if i<3:
            rows=[]
            for j in range(3):
                name='line%d%d'%(i,j)
                a,b=before[name],after[name]
                assert np.allclose(a[:,1:3],b[:,1:3])
                m=np.c_[a[:,1:3],a[:,2]+a[:,3],b[:,2]+b[:,3]]
                rows.append(dict(points=m.round(3).tolist(),mae=np.mean(abs(np.c_[a[:,3],b[:,3]]),axis=0).round(3).tolist()))
            view['lines']=rows
        doc[i]=view
    write_viewer(doc,out)

def write_viewer(doc,out):
    if any('ref' in v for v in doc.values()):
        raise ValueError('Only include model-derived fields and numeric measurements.')
    s=(root/'index.html').read_text().replace('__BANK__',json.dumps(doc,separators=(',',':'))).replace('__CODE__',(root/'sweep.js').read_text())
    out.write_text(s,encoding='utf-8')
    print('Saved',out,out.stat().st_size)
if __name__=='__main__':
    d=Path(sys.argv[1])
    import codec
    old,new,oldline,newline=sys.argv[2:6]
    keys={i:(old,new) for i in [1,0,2,17,15]}
    if len(sys.argv)>7:
        for i in [0,1,2]:keys[i]=(old,sys.argv[7])
    compile(d/'field',d/'curves'/(oldline+'.npz'),d/'curves'/(newline+'.npz'),Path(sys.argv[6]),keys,codec)
