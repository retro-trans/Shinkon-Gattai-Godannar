"""Write files into a copy of the disc image, regenerating EDC/ECC (Mode 2 Form 1)."""
import struct,numpy as np
RAW=2352
def _tables():
    f=[0]*256;b=[0]*256;e=[0]*256
    for i in range(256):
        j=(i<<1)^(0x11d if i&0x80 else 0); f[i]=j; b[i^j]=i
        x=i
        for _ in range(8): x=(x>>1)^(0xd8018001 if x&1 else 0)
        e[i]=x
    return np.array(f,np.uint8),np.array(b,np.uint8),np.array(e,np.uint32)
F,B,E=_tables()
def _ecc(sec,maj,mnr,mult,inc,off,dst):
    """sec: (n,2352) ; column-parallel P or Q parity"""
    size=maj*mnr; n=len(sec); src=sec[:,12:]
    idx=np.zeros((maj,mnr),np.int64)
    for M in range(maj):
        i=(M>>1)*mult+(M&1)
        for m in range(mnr):
            idx[M,m]=i; i+=inc
            if i>=size: i-=size
    a=np.zeros((n,maj),np.uint8); b=np.zeros((n,maj),np.uint8)
    for m in range(mnr):
        t=src[:,idx[:,m]]; a^=t; b^=t; a=F[a]
    a=B[F[a]^b]
    sec[:,dst:dst+maj]=a; sec[:,dst+maj:dst+2*maj]=a^b
def fix(sec):
    """sec: uint8 (n,2352) with sync/header/subheader/data set"""
    n=len(sec); crc=np.zeros(n,np.uint32)
    for i in range(16,2072): crc=(crc>>8)^E[(crc^sec[:,i])&255]
    for k in range(4): sec[:,2072+k]=(crc>>(8*k))&255
    hdr=sec[:,12:16].copy(); sec[:,12:16]=0
    _ecc(sec,86,24,2,86,0,0x81c); _ecc(sec,52,43,86,88,0,0x8c8)
    sec[:,12:16]=hdr
    return sec
def bcd(v): return v//10*16+v%10
def header(lba):
    f=lba+150; return bytes([bcd(f//4500),bcd(f//75%60),bcd(f%75),2])
class Writer:
    def __init__(s,path): s.f=open(path,'r+b'); s.f.seek(0,2); s.n=s.f.tell()//RAW
    def write(s,lba,data,last_eof=True):
        n=(len(data)+2047)//2048; data=data.ljust(n*2048,b'\0')
        sec=np.zeros((n,RAW),np.uint8)
        for i in range(n):
            sub=bytes([0,0,0x89 if i==n-1 and last_eof else 8,0])
            h=b'\0'+b'\xff'*10+b'\0'+header(lba+i)+sub*2+data[i*2048:i*2048+2048]
            sec[i,:2072]=np.frombuffer(h,np.uint8)
        s.f.seek(lba*RAW); s.f.write(fix(sec).tobytes()); s.n=max(s.n,lba+n)
    def replace(s,lba,sec):
        """{sector index: 2048 bytes} of a stream file: header and subheader of each sector are kept"""
        k=sorted(sec); a=np.zeros((len(k),RAW),np.uint8)
        for j,i in enumerate(k):
            s.f.seek((lba+i)*RAW); a[j]=np.frombuffer(s.f.read(RAW),np.uint8); assert not a[j,18]&0x20; a[j,24:2072]=np.frombuffer(sec[i],np.uint8)
        fix(a)
        for j,i in enumerate(k): s.f.seek((lba+i)*RAW); s.f.write(a[j].tobytes())
    def patch(s,lba,off,b):
        """change bytes of the user data of one sector"""
        s.f.seek(lba*RAW); sec=np.frombuffer(s.f.read(RAW),np.uint8).reshape(1,RAW).copy()
        sec[0,24+off:24+off+len(b)]=np.frombuffer(b,np.uint8); s.f.seek(lba*RAW); s.f.write(fix(sec).tobytes())
def selftest(path,lbas):
    from psxdisc import Disc
    d=Disc(path); bad=0
    for l in lbas:
        o=np.frombuffer(d.sector(l),np.uint8).reshape(1,RAW); c=o.copy(); c[0,2072:]=0
        if not (fix(c)==o).all(): bad+=1
    return bad
if __name__=='__main__':
    import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    print('sectors that differ after regeneration:',selftest(sys.argv[1],[16,22,23,25,1557,2335,159537,159600,160057]))
    from psxdisc import Disc
    d=Disc(sys.argv[1]); print([d.sector(l)[16:24].hex() for l in (25,49,50,1557,1594,2335,2396,159537,160057)])
