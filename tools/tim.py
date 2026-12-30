"""TIM decoding helpers + contact sheets of all images on the disc (work/ui/sheets)."""
import struct,os,glob,sys
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def c16(v): return ((v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3,255 if v else 0)
def tims(d):
    """yield (offset,w,h,bpp,cluts,pixels) for each TIM found in d"""
    p=0
    while True:
        p=d.find(b'\x10\0\0\0',p)
        if p<0: return
        if p%4 or p+8>len(d): p+=1; continue
        fl=struct.unpack_from('<I',d,p+4)[0]
        if fl not in(0,1,2,8,9): p+=1; continue
        q=p+8; cl=[]
        try:
            if fl&8:
                bl,x,y,w,h=struct.unpack_from('<IHHHH',d,q)
                if bl!=12+w*h*2 or w*h==0: p+=1; continue
                cl=[struct.unpack_from('<%dH'%w,d,q+12+2*w*i) for i in range(h)]; q+=bl
            bl,x,y,w,h=struct.unpack_from('<IHHHH',d,q)
            if bl<12+w*h*2 or w*h==0 or w>1024 or h>512 or q+bl>len(d)+4: p+=1; continue
        except struct.error: p+=1; continue
        yield p,w,h,fl&7,cl,d[q+12:q+12+w*h*2],(x,y),q+12
        p=q+12+w*h*2
def image(t,ci=0):
    p,w,h,b,cl,px=t[:6]
    if b==0: W=w*4; idx=[v for c in px for v in(c&15,c>>4)]
    elif b==1: W=w*2; idx=list(px)
    else:
        W=w; im=Image.new('RGBA',(W,h)); im.putdata([c16(v) for v in struct.unpack('<%dH'%(w*h),px)]); return im
    pal=[c16(v) for v in cl[ci]] if cl else [(i*16%256,)*3+(255,) for i in range(256)]
    if cl and b==0 and len(pal)>16: pal=pal[:16]
    pal+= [(255,0,255,255)]*(256-len(pal))
    im=Image.new('RGBA',(W,h)); im.putdata([pal[i] for i in idx[:W*h]]); return im
if __name__=='__main__':
    out=os.path.join(R,'work/ui/sheets'); os.makedirs(out,exist_ok=True)
    src=os.path.join(R,'work/source/files/DATA')
    for f in sorted(glob.glob(src+'/**/*.*',recursive=True)):
        d=open(f,'rb').read(); L=list(tims(d))
        if L: print(os.path.relpath(f,src),[(hex(t[0]),t[1]*(4,2,1)[t[3]],t[2],(4,8,16)[t[3]],len(t[4])) for t in L][:6],len(L))
