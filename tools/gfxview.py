"""Preview redrawn textures.  gfxview.py OUT.png name[:palette] ...   (each member of work/gfx/out drawn on a mid blue background)"""
from gfxlib import *
def show(names,cols=2,bg=(70,90,130)):
    I=[]
    for n in names:
        n,_,k=n.partition(':'); t=Tex(OUT+'/'+n+'.tmz'); a=t.pal(int(k or 0))[t.x].astype(float); al=np.minimum(a[...,3:]/128,1); I.append(Image.fromarray((a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)))
    w=max(i.width for i in I)+6; rows=[I[i:i+cols] for i in range(0,len(I),cols)]; W=Image.new('RGB',(w*cols,sum(max(i.height for i in r)+6 for r in rows))); y=0
    for r in rows:
        for j,i in enumerate(r): W.paste(i,(j*w,y))
        y+=max(i.height for i in r)+6
    return W
if __name__=='__main__': show(sys.argv[2:]).save(sys.argv[1])
