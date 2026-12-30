"""Read/write a MODE2/2352 PS1 disc image (ISO9660, Form1/Form2)."""
import struct
RAW=2352
class Disc:
    def __init__(s,path,mode='rb'):
        s.f=open(path,mode)
    def sector(s,lba):
        s.f.seek(lba*RAW); return s.f.read(RAW)
    def user(s,lba):
        return s.sector(lba)[24:24+2048]
    def read(s,lba,size):
        n=(size+2047)//2048
        s.f.seek(lba*RAW); raw=s.f.read(n*RAW)
        return b''.join(raw[i*RAW+24:i*RAW+24+2048] for i in range(n))[:size]
    def walk(s):
        pvd=s.user(16); assert pvd[1:6]==b'CD001'
        root=pvd[156:190]
        lba,size=struct.unpack_from('<I',root,2)[0],struct.unpack_from('<I',root,10)[0]
        yield from s._dir(lba,size,'')
    def _dir(s,lba,size,pre):
        d=s.read(lba,size); p=0; subs=[]
        while p<size:
            l=d[p]
            if l==0:
                p=(p//2048+1)*2048; continue
            e=d[p:p+l]; nl=e[32]; name=e[33:33+nl]
            el,sz=struct.unpack_from('<I',e,2)[0],struct.unpack_from('<I',e,10)[0]
            if name not in(b'\0',b'\1'):
                nm=name.decode('latin1').split(';')[0]
                if e[25]&2: subs.append((el,sz,pre+nm+'/'))
                else: yield dict(name=pre+nm,lba=el,size=sz,diroff=(lba,p),xa=e[33+nl+(1-nl%2):].hex())
            p+=l
        for a in subs: yield from s._dir(*a)
if __name__=='__main__':
    import sys
    d=Disc(sys.argv[1]); pvd=d.user(16)
    print(pvd[8:72],struct.unpack_from('<I',pvd,80)[0],pvd[813:830])
    for e in d.walk(): print('%7d %10d %s %s'%(e['lba'],e['size'],e['name'],e['xa']))
