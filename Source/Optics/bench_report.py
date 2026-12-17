"""Produce human-readable CSV with the units common to the two runs."""
from pathlib import Path
import shutil,numpy as np
def export(level,full,result):
    result.mkdir(exist_ok=True,parents=True)
    rows=[]
    for a in [0,45,84,108,136,158,'sky']:
        key='sky' if a=='sky' else str(float(a))
        l,p=[np.loadtxt(Path(d)/(tag+'-'+key+'.csv'),delimiter=',') for d,tag in [(level,'level'),(full,'production')]]
        assert np.all(l[:,0]==p[:,0])
        if key=='sky':
            q=np.c_[l,p[:,1:]]
            f='Hemisphere.csv';h='tilt deg,level R,level G,level B,film R,film G,film B'
        else:
            q=np.c_[l[:,:5],l[:,5:8],p[:,5:8],p[:,8]]
            f='Direct_%03d.csv'%a
            h='tilt deg,cos i,target R,target G,target B,level R,level G,level B,film R,film G,film B,projected G'
            i=np.argmax(l[:,6]);peak=l[i,6];rough=p[i,6]
            rows.append([a,len(l),l[i,0],peak,rough,100*(rough/peak-1)])
        np.savetxt(result/f,q,delimiter=',',fmt='%.10g',header=h,comments='')
    np.savetxt(result/'Peak.csv',rows,delimiter=',',header='sun deg,lit tiles,peak sample deg,level G,film G,relative percent',comments='',fmt='%.9g')
if __name__=='__main__':
    import sys
    export(*map(Path,sys.argv[1:4]))
