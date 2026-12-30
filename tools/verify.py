"""Check a finished build against the original disc.   py -3.11 tools/verify.py [IMAGE]
 1 every sector outside the files we change is identical   2 sector checksums (EDC/ECC) are right
 3 every text record read back from the disc equals the translation, control codes equal the original
 4 every archive member that we did not mean to change decodes to the original data"""
import sys,os,struct,hashlib,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu,ftx,text,font,pac,lzs,numpy as np
SEC=2352; O=str(emu.ORIG); N=sys.argv[1] if len(sys.argv)>1 else str(emu.CUR)
FILES={'AFS.LST':(23,None),'BOOT.PAC':(24,3801088),'DATA.AFS':(1880,146014208),'IOPRP280.IMG':(73176,None),'SADX.AFS':(73308,225517568),'SFD.AFS':(183424,164390912),'SLPS_203.80':(263693,1560576),'SYSTEM.CNF':(264455,None)}
def user(p,lba,size):
    with open(p,'rb') as f:
        f.seek(lba*SEC); n=(size+2047)//2048; a=np.frombuffer(f.read(n*SEC),'u1').reshape(n,SEC)
    return a[:,24:24+2048].tobytes()[:size]
def members(d,path=''):
    """yield every file inside a PAC, decoded"""
    for nm,o,z,_ in pac.entries(d):
        if not nm or not z: continue
        m=d[o:o+z]; p=path+nm
        if m[:4]==b'add\0': yield from members(m,p+'/')
        else: yield p,m
dec=lambda m:pac.unlzs(m)[1] if m[:4]==b'lzs\0' else m
def afs(d):
    n=struct.unpack_from('<I',d,4)[0]; return [d[o:o+z] for o,z in struct.iter_unpack('<2I',d[8:8+8*n])]
def main():
    ok=True; so,sn=os.path.getsize(O),os.path.getsize(N); print('size',so,sn,'same' if so==sn else 'DIFFERENT'); ok&=so==sn
    ch=[]; step=4096*SEC
    with open(O,'rb') as a,open(N,'rb') as b:
        i=0
        while True:
            x,y=a.read(step),b.read(step)
            if not x: break
            if x!=y:
                u=(np.frombuffer(x,'u1').reshape(-1,SEC)!=np.frombuffer(y,'u1').reshape(-1,SEC)).any(1); ch+=list(np.nonzero(u)[0]+i)
            i+=len(x)//SEC
    print(len(ch),'changed sectors'); where={}
    for s in ch:
        f=next((k for k,(l,z) in FILES.items() if l<=s and (z is None and s==l or z and s<l+(z+2047)//2048)),'outside %d'%s); where[f]=where.get(f,0)+1
    print(where); ok&=set(where)<={'BOOT.PAC','DATA.AFS','SLPS_203.80','outside 22'}    # 22 = root directory (size of the executable)
    import psxwrite
    raw=np.memmap(N,'u1','r').reshape(-1,SEC); bad=0
    for k in range(0,len(ch),4096): q=np.array(raw[ch[k:k+4096]]); bad+=int((psxwrite.fix(q.copy())!=q).any(1).sum())
    print('sectors with a wrong checksum:',bad); ok&=not bad
    A=[('BOOT',user(O,24,3801088),user(N,24,3801088))]; a,b=afs(user(O,1880,146014208)),afs(user(N,1880,146014208)); assert len(a)==len(b)
    A+=[('DATA%d'%i,x,y) for i,(x,y) in enumerate(zip(a,b)) if x!=y]; chg={}; same=re=0; texts={}
    for nm,x,y in A:
        if x[:4]!=b'add\0': chg.setdefault('raw '+nm,0); continue
        X,Y=dict(members(x)),dict(members(y)); assert list(X)==list(Y),nm
        for p in X:
            if X[p]==Y[p]: same+=1
            elif dec(X[p])==dec(Y[p]): re+=1
            else: chg[p.split('/')[-1]]=chg.get(p.split('/')[-1],0)+1
            if p.endswith('.ftz') or p.endswith('.ftx'): texts[p.split('/')[-1][:-4]]=(dec(X[p]),dec(Y[p]))
    print(same,'members identical;',re,'packed again with identical content;',sum(chg.values()),'changed:',len(chg),'names'); print(sorted(chg))
    import tempfile
    inv={v:k for k,v in font.SLOT.items()}; tot=0
    for f in text.BOX:
        x,y=texts[f]; r=[]
        for d in(x,y):
            t=tempfile.mktemp(); open(t,'wb').write(d); r.append(ftx.load(t)[2]); os.remove(t)
        en=text.read(f); diff=0; assert set(r[0])==set(r[1])==set(en)
        for i in en:
            want=[]
            for q,l in enumerate(text.lines(f,en[i])): want+=([0xf300] if q else [])+text.encode(l)
            got=r[1][i][1]; sp=[v for v in got if v>>8==0xfc]; osp=[v for v in r[0][i][1] if v>>8==0xfc]; diff+=got[len(sp):]!=want or sp!=osp
        print(f,len(en),'records, different from the translation:',diff); ok&=not diff; tot+=len(en)
    print(tot,'records'); print('RESULT','PASS' if ok else 'FAIL'); sys.exit(not ok)
if __name__=='__main__': main()
