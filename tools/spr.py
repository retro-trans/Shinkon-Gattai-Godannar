"""SPR sprite sheets.  py -3.11 tools/spr.py FILE.spz.un  : list sprites (rectangles in pixels)"""
import struct,sys
from collections import namedtuple
Part=namedtuple('Part','pos tex0 pal alpha tex flag x0 y0 x1 y1 u0 v0 u1 v1')
class Spr:
    def __init__(s,d):
        assert d[:4]==b'spr\0'; s.d=bytearray(d); s.ntex,_,s.n=struct.unpack_from('<III',d,8); a,b=struct.unpack_from('<II',d,0x60)
        s.off=struct.unpack_from('<%dI'%s.n,d,a); T=struct.unpack_from('<%dI'%(s.ntex+1),d,b)[1:]
        s.tex=[d[t:d.index(b'\0',t)].decode() for t in T]
    def texlist(s,i): o=s.off[i]; n=struct.unpack_from('<H',s.d,o)[0]; return struct.unpack_from('<%dH'%n,s.d,o+0x20)
    def head(s,i): return struct.unpack_from('<HHHH8i',s.d,s.off[i])
    def parts(s,i):
        o=s.off[i]
        if struct.unpack_from('<H',s.d,o)[0]==0 and struct.unpack_from('<H',s.d,o+2)[0]==0: return []
        _,h,n=struct.unpack_from('<HHH',s.d,o); r=[]
        for k in range(n):
            p=o+h+0x34*k; t0,pal,al,tx,fl=struct.unpack_from('<QIIHH',s.d,p); r.append(Part(p,t0,pal,al,tx,fl,*[v/16 for v in struct.unpack_from('<8i',s.d,p+0x14)]))
        return r
    def setrect(s,pos,**k):
        """change part fields given in pixels: x0..v1"""
        for f,v in k.items(): struct.pack_into('<i',s.d,pos+0x14+4*'x0 y0 x1 y1 u0 v0 u1 v1'.split().index(f),round(v*16))
if __name__=='__main__':
    s=Spr(open(sys.argv[1],'rb').read()); print(s.tex,s.n)
    for i in range(s.n):
        P=s.parts(i)
        if P:
            print(i,'@%x'%s.off[i],s.head(i))
            for p in P: print('    %x pal %x a %x tex %d fl %x t0 %x  xy %g,%g..%g,%g  uv %g,%g..%g,%g  %gx%g'%(p.pos,p.pal,p.alpha,p.tex,p.flag,p.tex0,p.x0,p.y0,p.x1,p.y1,p.u0,p.v0,p.u1,p.v1,p.u1-p.u0,p.v1-p.v0))
