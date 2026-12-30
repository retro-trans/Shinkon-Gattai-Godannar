"""AFS archives.  py -3.11 tools/afs.py ARCHIVE [N]  : list entries (number, offset, size, date, name, magic)"""
import struct,sys
class AFS:
    def __init__(s,path):
        s.f=open(path,'rb'); h=s.f.read(8); assert h[:4]==b'AFS\0'; n=struct.unpack('<I',h[4:])[0]
        t=s.f.read(8*n+8); v=struct.unpack('<%dI'%(2*n+2),t); s.e=[(v[2*i],v[2*i+1]) for i in range(n)]; s.toc=(v[2*n],v[2*n+1]); s.names=None
        if not s.toc[0] and s.e:   # directory pointer may sit just before the first entry
            s.f.seek(s.e[0][0]-8); s.toc=struct.unpack('<2I',s.f.read(8))
        if s.toc[0]:
            s.f.seek(s.toc[0]); d=s.f.read(s.toc[1])
            if len(d)>=48*n: s.names=[d[48*i:48*i+32].split(b'\0')[0].decode('cp932','replace') for i in range(n)]
    def get(s,i,n=None): o,z=s.e[i]; s.f.seek(o); return s.f.read(z if n is None else min(n,z))
if __name__=='__main__':
    a=AFS(sys.argv[1]); N=int(sys.argv[2]) if len(sys.argv)>2 else 1<<30
    print(len(a.e),'entries, toc',a.toc)
    for i,(o,z) in enumerate(a.e[:N]): print(i,hex(o),z,a.names[i] if a.names else '-',a.get(i,16).hex(' '),a.get(i,16))
