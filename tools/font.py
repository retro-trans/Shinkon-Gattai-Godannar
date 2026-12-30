"""English variable-width font for font.fnt.   py -3.11 tools/font.py -> work/font/font.fnt, work/font/preview_*.png
Glyph cells are 24x24 4bpp; the width table holds the pen advance.  Every text site is set to a spacing of -4,
so a glyph's stored width is its natural advance + 4 and its ink starts 2 px into the cell (room for the outline)."""
import struct,sys,os,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'..')
TTF=H+'/fonts/Roboto_Condensed-Bold.ttf'; SRC=R+'/work/source/text/font.fnt'; OUT=R+'/work/font/font.fnt'
SIZE,SQ,BASE,DX=21,.88,18,-4      # em size, horizontal squeeze (the 512-wide frame is shown 4:3), baseline row, site spacing
W0,G0=0x4b0,0xc30
SLOT={' ':0,',':1,'.':2,'·':3,'?':4,'!':5,'—':7,'/':8,'~':9,'…':10,'”':11,'(':12,')':13,'×':19,'$':20,'%':21,'#':22,'&':23,'△':24,'♪':29}
SLOT.update({chr(48+i):30+i for i in range(10)}); SLOT.update({chr(65+i):40+i for i in range(26)}); SLOT.update({chr(97+i):66+i for i in range(26)})
for i,c in enumerate("'\":;-+“‘’*=<>[]éèàäöüçÉ☆○□→←↑↓@_|"): SLOT.setdefault(c,92+i)
KEEP='△♪→←↑↓'                    # original glyph bitmaps kept
OLD={'△':24,'→':25,'←':26,'↑':27,'↓':28,'♪':29}; SLOT.update(OLD)
PAL=[(0,0),(8,0),(0x13,0x5a),(0x1f,0x5d),(0x2b,0x60),(0x37,0x64),(0x42,0x67),(0x4e,0x6a),(0x52,0x6e),(0x5f,0x75),(0x7d,0x80),(0xa9,0x80),(0xd4,0x80),(0xe0,0x80),(0xf1,0x80),(0xff,0x80)]
_f={}
def font(s):
    if s not in _f: _f[s]=ImageFont.truetype(TTF,s)
    return _f[s]
def cover(c,S=8,size=SIZE,sq=SQ,base=BASE,x0=2):
    """anti-aliased coverage of one glyph in a 24x24 cell"""
    big=Image.new('L',(64*S,24*S)); ImageDraw.Draw(big).text((8*S,base*S),c,font=font(size*S),fill=255,anchor='ls')
    w=big.width; b=big.transform((24*S,24*S),Image.AFFINE,(1/sq,0,8*S-x0*S/sq,0,1,0),Image.BICUBIC)
    return np.asarray(b.resize((24,24),Image.BOX)).astype(float)/255
def ring(a):
    p=np.pad(a,1); k=np.zeros_like(p); d=np.zeros_like(p)
    for y,x in ((0,1),(0,-1),(1,0),(-1,0)): k=np.maximum(k,np.roll(p,(y,x),(0,1)))
    for y,x in ((1,1),(1,-1),(-1,1),(-1,-1)): d=np.maximum(d,np.roll(p,(y,x),(0,1)))
    return k[1:-1,1:-1],d[1:-1,1:-1]
def glyph(c):
    f=np.clip(cover(c)*1.15,0,1); k,d=ring(f); g=np.zeros((24,24),np.uint8)
    o=np.maximum(k,d*.75)
    g[o>.15]=2; g[o>.45]=3; g[o>.75]=4
    lum=0x37+f*(255-0x37); L=np.array([PAL[i][0] for i in range(5,16)])
    m=f>.12; g[m]=5+np.abs(lum[...,None]-L).argmin(-1)[m]
    return g
def adv(c): return font(SIZE*8).getlength(c)/8*SQ
def width(c): return int(round(adv(c)))+1
def pack(g):
    v=g.reshape(-1); return bytes((v[::2]|v[1::2]<<4).astype(np.uint8))
def build():
    d=bytearray(open(SRC,'rb').read())
    for c,s in SLOT.items():
        if c in KEEP: w=struct.unpack_from('<H',d,W0+2*s)[0]&255; continue
        struct.pack_into('<H',d,W0+2*s,(width(c) if c!=' ' else 5)-DX)
        d[G0+304*s+16:G0+304*s+304]=pack(glyph(c) if c!=' ' else np.zeros((24,24),np.uint8))
    return bytes(d)
class Game:
    """reads the converted font back and draws text the way the game does"""
    def __init__(s,path=OUT):
        s.d=open(path,'rb').read(); s.w=struct.unpack_from('<960H',s.d,W0)
    def g(s,i):
        b=np.frombuffer(s.d[G0+304*i+16:G0+304*i+304],np.uint8); return np.stack([b&15,b>>4],1).reshape(24,24)
    def width(s,t): return sum((s.w[SLOT[c]]&255)+DX for c in t)
    def draw(s,im,x,y,text,dy=-1,tint=(1,1,1)):
        a=np.asarray(im).astype(float); X=x
        for c in text:
            if c=='\n': X=x; y+=23+dy; continue
            i=SLOT[c]; w=s.w[i]&255; g=s.g(i)[:,:min(w,24)]
            for (r,q),v in np.ndenumerate(g):
                if v>1 and 0<=y+r<a.shape[0] and 0<=X+q<a.shape[1]:
                    l,al=PAL[v]; al/=128; a[y+r,X+q]=a[y+r,X+q]*(1-al)+np.array(tint)*l*al
            X+=w+DX
        return Image.fromarray(a.clip(0,255).astype(np.uint8))
def screen(im,z=2): return im.resize((640*z//2*1,448*z//2*1),Image.BICUBIC) if z!=1 else im
if __name__=='__main__':
    os.makedirs(os.path.dirname(OUT),exist_ok=True); d=build(); open(OUT,'wb').write(d); g=Game(); assert len(set(SLOT.values()))==len(SLOT)
    json.dump({c:g.width(c) for c in SLOT},open(R+'/work/font/metrics.json','w',encoding='utf8'),ensure_ascii=False)
    low='abcdefghijklmnopqrstuvwxyz'; print('avg lower',sum(map(g.width,low))/26,'pangram',g.width('The quick brown fox jumps over the lazy dog.'),'px /44 chars')
    im=Image.new('RGB',(512,448),(60,80,120)); a=np.asarray(im).copy(); a[224:]=(200,190,170); im=Image.fromarray(a)
    T='The quick brown fox jumps over the lazy dog.\nABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789\nabcdefghijklmnopqrstuvwxyz\n.,?!…—-~\'":;()/%&#+*=<>[]“”‘’ éèàäöüçÉ @_|\n△→←↑↓♪ ×$·'
    im=g.draw(im,32,8,T); im=g.draw(im,32,230,T)
    im.save(R+'/work/font/preview_set.png'); im.resize((1280,896),Image.BICUBIC).save(R+'/work/font/preview_set_4x3.png')
