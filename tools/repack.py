"""PAC rebuild.  repack(pac, edits, limit) : edits {member path: new decoded bytes}; other members keep their bytes.
If the result is larger than limit, untouched LZS members are re-encoded (largest first) until it fits.
py -3.11 tools/repack.py   -> proves that an unchanged rebuild of every PAC is byte-identical"""
import struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pac,lzs
def join(d,M):
    """M {entry index: new member bytes}"""
    E=pac.entries(d); first=min((o for _,o,z,_ in E if z),default=len(d)); out=bytearray(d[:first]); seen={}
    order=sorted(range(len(E)),key=lambda i:(E[i][1],i))
    for i in order:
        nm,o,z,p=E[i]
        if not z: continue  # group marker
        if (o,z) in seen and i not in M: struct.pack_into('<2I',out,p,*seen[o,z]); continue
        m=M.get(i,d[o:o+z])
        while len(out)%16: out.append(0)
        n=len(out); out+=m; struct.pack_into('<2I',out,p,n,len(m)); seen[o,z]=(n,len(m))
    end=max((o+z for _,o,z,_ in E if z),default=len(d)); tail=d[end:]
    if tail and set(tail)=={0} and len(out)<len(d): out+=bytes(len(d)-len(out))   # BOOT.PAC is padded to a fixed size
    return bytes(out)
def tree(d,edits,path=''):
    M={}
    for i,(nm,o,z,_) in enumerate(pac.entries(d)):
        if not nm: continue
        m=d[o:o+z]; p=path+nm
        if m[:4]==b'add\0':
            if any(k.startswith(p+'/') for k in edits): M[i]=tree(m,edits,p+'/')
        elif p in edits: M[i]=lzs.enc(m,edits[p]) if m[:4]==b'lzs\0' else edits[p]
    r=bytearray(join(d,M)); 
    if struct.unpack_from('<I',d,0x14)[0]==len(d) or M: struct.pack_into('<I',r,0x14,len(r)-(len(d)-struct.unpack_from('<I',d,0x14)[0]))
    return bytes(r)
def repack(d,edits,limit,strict=True):
    have={p for p,_,_ in pac.walk(d)}; assert set(edits)<=have,sorted(set(edits)-have)[:5]
    r=tree(d,edits); extra=0
    if len(r)>limit:
        L=sorted(((len(m),p,m) for p,k,m in pac.walk(d) if k=='lzs' and p not in edits),reverse=True); E=dict(edits)
        while len(r)>limit and L:
            need=len(r)-limit; got=0
            while L and got<need+64:
                z,p,m=L.pop(0); u=pac.unlzs(m)[1]; E[p]=u; got+=z-len(lzs.enc(m,u)); extra+=1
            r=tree(d,E)
    assert len(r)<=limit or not strict,(len(r),limit)
    return r,extra
def one(j):
    nm,d=j; r=tree(d,{}); return nm,len(d),r==d,struct.unpack_from('<I',d,0x14)[0]-len(d), r!=d and next((i for i in range(min(len(r),len(d))) if r[i]!=d[i]),-1)
if __name__=='__main__':
    from afs import AFS; from multiprocessing import Pool
    S=pac.SRC; a=AFS(S+'/disc/DATA.AFS'); J=[(a.names[i],a.get(i)) for i in range(len(a.e)) if a.get(i,4)==b'add\0']+[('BOOT.PAC',open(S+'/disc/BOOT.PAC','rb').read())]
    with Pool(8) as P: R=P.map(one,J)
    print(len(R),'PACs, identical',sum(r[2] for r in R)); [print(r) for r in R if not r[2]][:8]; print({r[3] for r in R})
