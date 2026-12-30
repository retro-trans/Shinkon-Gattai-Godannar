"""PAC containers and LZS members.  py -3.11 tools/pac.py dump  -> unpack every PAC of DATA.AFS and BOOT.PAC to work/source/pac"""
import struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); SRC=os.path.join(R,'work/source')
def entries(d):
    """[(name, offset, size, name position)] of a PAC"""
    assert d[:4]==b'add\0'; _,h,n=struct.unpack_from('<III',d,4); p=h; out=[]
    for _ in range(n):
        o,z,a,b=struct.unpack_from('<4I',d,p); q=d.index(b'\0',p+16); nm=d[p+16:q].decode('cp932')
        out.append((nm,o,z,p)); p+=16+(q+1-(p+16)+3)//4*4
    return out
def unlzs(d):
    assert d[:4]==b'lzs\0'; q=d.index(b'\0',0x20); name=d[0x20:q].decode('cp932'); B=0x20+(q+1-0x20+3)//4*4
    v,h,n,fb,lb,cs=struct.unpack_from('<HHIHHI',d,B); assert (v,h,fb)==(3,0x18,0x20),(v,h,fb,lb)
    p=B+h; o=bytearray(); fl=0; k=0
    while len(o)<n:
        if not k: fl=int.from_bytes(d[p:p+4],'little'); p+=4; k=32
        if fl&1: o.append(d[p]); p+=1
        else:
            w=d[p]<<8|d[p+1]; p+=2; s=w>>lb; l=(w&((1<<lb)-1))+3
            if s==0: raise ValueError('zero distance at %x'%p)
            for _ in range(l): o.append(o[-s])
        fl>>=1; k-=1
    return name,bytes(o[:n]),p,len(o)-n
def walk(d,path=''):
    """yield (path, kind, data)"""
    if d[:4]==b'add\0':
        for nm,o,z,_ in entries(d):
            if not nm: continue  # group marker
            m=d[o:o+z]
            if m[:4]==b'add\0': yield from walk(m,path+nm+'/')
            elif m[:4]==b'lzs\0': yield path+nm,'lzs',m
            else: yield path+nm,'raw',m
def one(job):
    nm,d=job; out=[]
    for p,k,m in walk(d,nm+'/'):
        orig=p; info=''
        if k=='lzs':
            rn,m2,end,over=unlzs(m); info='%s end=%x/%x over=%d'%(rn,end,len(m),over); m=m2; p=p+'.un'
        f=os.path.join(SRC,'pac',p); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(m)
        out.append('%s\t%s\t%d\t%s\t%s'%(orig,k,len(m),m[:8].hex(),info))
    return out
if __name__=='__main__':
    from afs import AFS; from multiprocessing import Pool
    a=AFS(SRC+'/disc/DATA.AFS'); J=[(a.names[i],a.get(i)) for i in range(len(a.e))]+[('BOOT.PAC',open(SRC+'/disc/BOOT.PAC','rb').read())]
    J.sort(key=lambda j:-len(j[1]))
    with Pool(12) as P: r=[x for l in P.imap_unordered(one,J) for x in l]
    open(SRC+'/members.txt','w',encoding='utf8').write('\n'.join(sorted(r))); print(len(r))
