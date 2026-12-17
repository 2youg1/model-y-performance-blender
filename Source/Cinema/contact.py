"""Contact sheet of nine original renders, in editorial order."""
from PIL import Image, ImageDraw, ImageFont
from preview import read,grade,shots
from pathlib import Path
import sys
def font(s,kind=''):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+kind+'.ttf',s)
def make(folder,where):
    bg='#101215';silver='#f2f5f9';note='#a6b6c7'
    w=640;h=268;gap=20;pad=52
    iw=2*pad+3*w+2*gap
    doc=Image.new('RGB',(iw,1196),bg)
    pen=ImageDraw.Draw(doc)
    def text(x,y,title,sz,ink=silver,kind='',side='ls'):
        pen.text((x,y),title,font=font(sz,kind),fill=ink,anchor=side)
    text(pad,75,'Q U I C K S I L V E R',40,silver,'-Bold')
    text(iw-pad,73,'MODEL Y PERFORMANCE     /     00:34     /     24 FPS',23,note,'Mono','rs')
    chosen=[41,97,268,360,436,492,624,669,816]
    for j,(s,k) in enumerate(zip(shots,chosen)):
        x=pad+(j%3)*(gap+w);y=119+j//3*(h+85)
        frame=grade(read(folder,k)[0],s,k,output=(w,h))
        doc.paste(Image.fromarray(frame[:,:,::-1]),(x,y))
        text(x,y+h+38,s.id,22,note,'Mono')
        text(x+63,y+h+38,s.title,23)
        text(x+w,y+h+38,'00:%02d'%(int((s.first-1)/24)),21,note,'Mono','rs')
    doc.save(where,quality=96,subsampling=0)
if __name__=='__main__':make(Path(sys.argv[1]),Path(sys.argv[2]))
