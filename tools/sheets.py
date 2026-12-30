"""Contact sheets of textures: tools/sheets.py OUT.png COLS CELL name name ...  (4-bit textures as grey index images)"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image,ImageDraw
from tm2 import *
J=json.load(open(R+'/work/source/textures.json'))
def pic(n,k=None):
    d=open(R+'/work/source/pac/'+J[n]['where'][0]+'.un','rb').read(); H=head(d)
    if H['it']==4 and k is None: return Image.fromarray((idx(d,H)*17).astype(np.uint8)).convert('RGB')
    a=Image.fromarray(rgba(d,k or 0)); b=Image.new('RGBA',a.size,(70,70,90,255)); b.alpha_composite(a); return b.convert('RGB')
def sheet(out,cols,cell,names):
    rows=(len(names)+cols-1)//cols; S=Image.new('RGB',(cols*cell,rows*(cell+12)),'navy'); D=ImageDraw.Draw(S)
    for i,n in enumerate(names):
        a=pic(n); s=cell/max(a.size); a=a.resize((int(a.width*s),int(a.height*s)),Image.LANCZOS); x,y=i%cols*cell,i//cols*(cell+12); S.paste(a,(x,y+12)); D.text((x+2,y),n,fill='yellow')
    S.save(out)
if __name__=='__main__': sheet(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:])
