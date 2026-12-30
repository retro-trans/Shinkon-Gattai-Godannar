"""Shared helpers for redrawing texture text: anti-aliased label rendering, palette matching, atlas packing, sprite rectangle edits."""
import os,sys,struct,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import tm2,spr,sprview
R=tm2.R; P=R+'/work/source/pac'; OUT=R+'/work/gfx/out'
RC=os.path.dirname(os.path.abspath(__file__))+'/fonts/Roboto_Condensed-Bold.ttf'; NS=r'C:\Windows\Fonts\NotoSansJP-VF.ttf'
S=6
def font(face,size,wght=900):
    f=ImageFont.truetype(face,size)
    if face==NS: f.set_variation_by_axes([wght])
    return f
def line(text,face=RC,size=18,sx=.88,shear=0,track=0,wght=900,rise=0):
    """coverage of one line (h x w), row of the baseline at the first letter.  shear = lean to the right, rise = upward slope of the line"""
    f=font(face,int(size*S),wght); w=sum(f.getlength(c)+track*S/sx for c in text); pad=int(size*S/2)
    big=Image.new('L',(int(w)+2*pad,int(size*S*2))); d=ImageDraw.Draw(big); x=pad; by=int(size*S*1.4)
    for c in text: d.text((x,by),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)+track*S/sx
    x0=int(size*S*.5); W=int((w*sx+shear*size*S*1.2+x0*2)/S)+2; y0=math.ceil(rise*W)*S; H=(big.height+y0)//S+1
    m=(1/sx+shear*rise/sx,shear/sx,pad-(x0+shear*by+shear*y0)/sx,rise,1,-y0)
    im=big.transform((W*S,H*S),Image.AFFINE,m,Image.BICUBIC)
    return np.asarray(im.resize((W,H),Image.BOX)).astype(float)/255,(by+y0-rise*x0)/S
def ink(g,t=.08):
    ys=np.where((g>t).any(1))[0]; xs=np.where((g>t).any(0))[0]; return xs[0],ys[0],xs[-1]+1,ys[-1]+1
def fit(text,W,H,size,face=RC,sx=.88,minsx=.55,shear=0,align='c',wght=900,lead=None,track=0,m=2,rise=0,dy=0):
    """text ('|' = new line) in a W x H cell, centred on cap height; narrower letters are used when a line is too wide"""
    L=text.split('|'); lead=lead or size*.95; q=sx
    while True:
        G=[line(t,face,size,q,shear,track,wght,rise) for t in L]; w=max(ink(g)[2]-ink(g)[0] for g,_ in G)
        if w<=W-2*m or q<=minsx: break
        q*=max(.9,(W-2*m)/w)*.995
    assert w<=W-2*m+1,(text,w,W)
    cap=size*(.711 if face==RC else .733); out=np.zeros((H,W)); tot=cap+lead*(len(L)-1); y=(H-tot)/2+cap+dy
    if not rise:      # lift the block when a descender would leave the cell
        g,b=G[-1]; low=round(y+lead*(len(L)-1))-round(b)+ink(g,.3)[3]; y-=max(0,low+1-H)
    for g,b in G:
        x0,y0,x1,y1=ink(g); lw=x1-x0; X=m if align=='l' else (W-lw)//2 if align=='c' else W-m-lw; Y=round(y)-round(b)
        if rise: Y=(H-(y1-y0))//2-y0
        for r in range(max(0,y0),y1):
            if 0<=Y+r<H: out[Y+r,X:X+lw]=np.maximum(out[Y+r,X:X+lw],g[r,x0:x1][:W-X])
            elif g[r,x0:x1].max()>.3: raise ValueError('%r clipped at row %d of %d'%(text,Y+r,H))
        y+=lead
    return out
def grow(g,r):
    """dilate by r pixels (round, soft)"""
    n=int(math.ceil(r))+1; p=np.pad(g,n); o=np.zeros_like(p)
    for y in range(-n,n+1):
        for x in range(-n,n+1):
            k=max(0,min(1,r+.5-math.hypot(x,y)))
            if k: o=np.maximum(o,np.roll(p,(y,x),(0,1))*k)
    return o[n:-n,n:-n]
def blur(g,s):
    k=int(3*s)+1; x=np.arange(-k,k+1); w=np.exp(-x*x/2/s/s); w/=w.sum(); p=np.pad(g,k)
    p=np.apply_along_axis(lambda v:np.convolve(v,w,'same'),0,p); p=np.apply_along_axis(lambda v:np.convolve(v,w,'same'),1,p); return p[k:-k,k:-k]
def over(dst,rgb,a):
    """straight-alpha composite of colour rgb (or h x w x 3) with coverage a onto dst (h x w x 4, 0..1)"""
    rgb=np.broadcast_to(np.asarray(rgb,float)/(255 if np.max(rgb)>1.01 else 1),dst.shape[:2]+(3,)); A=a+dst[...,3]*(1-a); o=dst.copy()
    with np.errstate(all='ignore'): o[...,:3]=np.where(A[...,None]>0,(rgb*a[...,None]+dst[...,:3]*(dst[...,3]*(1-a))[...,None])/A[...,None],0)
    o[...,3]=A; return o
def grad(h,w,a,b,y0=0,y1=None):
    t=np.clip((np.arange(h)-y0)/max(1,(y1 or h)-1-y0),0,1)[:,None,None]; return np.broadcast_to(np.array(a,float)*(1-t)+np.array(b,float)*t,(h,w,3))
def quant(im,pal,allow=None):
    """nearest palette entry in premultiplied colour + alpha"""
    p=pal.astype(float).copy(); p[:,3]=np.minimum(p[:,3]/128,1); p[:,:3]=p[:,:3]/255*p[:,3:]; q=im.copy(); q[...,:3]*=q[...,3:]
    d=((q[:,:,None]-p[None,None])**2*np.array([1,1,1,1.6])).sum(-1)
    if allow is not None: m=np.ones(len(p),bool); m[list(allow)]=False; d[...,m]=9
    return d.argmin(-1).astype(np.uint8)
class Tex:
    def __init__(s,path):
        s.name=os.path.basename(path).replace('.tmz.un','.tmz'); s.d=bytearray(open(path,'rb').read()); s.H=tm2.head(s.d); s.x=tm2.idx(s.d,s.H).copy()
    def pal(s,k=0): return tm2.pal(bytes(s.d),s.H,k)
    def put(s,x,y,i): s.x[y:y+i.shape[0],x:x+i.shape[1]]=i
    def bytes(s):
        v=s.x.reshape(-1)
        if s.H['it']==4: v=v[::2]|v[1::2]<<4
        s.d[s.H['ip']:s.H['ip']+len(v)]=v.astype(np.uint8).tobytes(); return bytes(s.d)
    def save(s): save(s.name,s.bytes())
def save(name,b): os.makedirs(OUT,exist_ok=True); open(OUT+'/'+name,'wb').write(b)
class Sheet:
    """a sprite file; move() points every part that used one rectangle of a texture at a new one"""
    def __init__(s,path): s.path=path; s.s=spr.Spr(open(path,'rb').read()); s.A=sprview.assign(s.s,os.path.dirname(path)); s.name=os.path.basename(path).replace('.spz.un','.spz'); s.done=set()
    def cells(s,tex,skip=()): return sprview.cells(s.s,{i:m for i,m in s.A.items() if i not in skip},tex)
    def move(s,parts,uv,anchor='c',dx=0,dy=0,hide=False):
        for i,p in parts:
            assert p.pos not in s.done; s.done.add(p.pos); w,h=uv[2]-uv[0],uv[3]-uv[1]
            kx=(p.x1-p.x0)/(p.u1-p.u0); ky=(p.y1-p.y0)/(p.v1-p.v0); w*=kx; h*=ky; cy=(p.y0+p.y1)/2+dy
            x0={'c':(p.x0+p.x1)/2-w/2,'l':p.x0,'r':p.x1-w}[anchor]+dx
            if hide: s.s.setrect(p.pos,x1=p.x0,y1=p.y0); continue
            s.s.setrect(p.pos,x0=round(x0),y0=round(cy-h/2),x1=round(x0)+w,y1=round(cy-h/2)+h,u0=uv[0],v0=uv[1],u1=uv[2],v1=uv[3]); s.bbox(i)
    def bbox(s,i):
        """header: x0,x1,y0,y1 in pixels, radius*16, radius as float (only ever enlarged)"""
        o=s.s.off[i]; h=list(struct.unpack_from('<4i',s.s.d,o+8)); r=struct.unpack_from('<f',s.s.d,o+0x1c)[0]
        for p in s.s.parts(i):
            h=[min(h[0],math.floor(p.x0)),max(h[1],math.ceil(p.x1)),min(h[2],math.floor(p.y0)),max(h[3],math.ceil(p.y1))]
            r=max(r,math.ceil(max(math.hypot(x,y) for x in (p.x0,p.x1) for y in (p.y0,p.y1))))
        struct.pack_into('<4iif',s.s.d,o+8,*h,int(r*16),r)
    def save(s): save(s.name,bytes(s.s.d))
def pack(tex,keep,items,area=None,at=None,gap=1):
    """place rectangles [(w,h)] in the free part of an atlas; keep = rectangles still in use. Returns positions, clears the free part."""
    h,w=tex.x.shape; used=np.ones((h,w),bool); a=area or [(0,0,w,h)]
    for x0,y0,x1,y1 in a: used[y0:y1,x0:x1]=False
    for x0,y0,x1,y1 in keep: used[max(0,int(y0)-1):int(y1)+1,max(0,int(x0)-1):int(x1)+1]=True     # one pixel margin
    tex.x[~used]=0; pos=[None]*len(items)
    if at:
        for (x,y),(W,H) in zip(at,items): assert not used[y:y+H,x:x+W].any(),('overlap',x,y,W,H); used[y:y+H,x:x+W]=True
        return at
    for i in sorted(range(len(items)),key=lambda i:(-items[i][1],-items[i][0])):
        W,H=items[i]; I=np.pad(used.astype(int).cumsum(0).cumsum(1),((1,0),(1,0))); n=(I[H+gap:,W+gap:]-I[:-H-gap,W+gap:]-I[H+gap:,:-W-gap]+I[:-H-gap,:-W-gap])
        c=np.argwhere(n[:,:]==0); assert len(c),('no room',i,items[i]); y,x=c[np.lexsort((c[:,1],c[:,0]))[0]]; used[y:y+H+gap,x:x+W+gap]=True; pos[i]=(int(x),int(y))
    return pos
