"""FTXT text files.  py -3.11 tools/ftx.py -> work/source/script/<file>.json   {id: {jp, codes...}}
Layout: 'FTXT', u32 0, u32 0x10, u32 last index, name[0x20], u16 pointers from 0x30 (0 = no record), then u16 codes ended by 0xffff."""
import struct,os,json,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from charset import S
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); T=os.path.join(R,'work/source/text')
FILES='system sample vs minivs story00 story01 story02'.split()
def load(p):
    d=open(p,'rb').read(); n=struct.unpack_from('<I',d,12)[0]
    P=struct.unpack_from('<%dH'%n,d,0x30); first=min(x for x in P if x)
    rec={}
    for i,x in enumerate(P):
        if not x: continue
        q=x; c=[]
        while True:
            v=struct.unpack_from('<H',d,q)[0]; q+=2
            if v==0xffff: break
            c.append(v)
        rec[i]=(x,c,q)
    return d,n,rec
def show(c): return ''.join(S[v] if v<960 else '{%04x}'%v for v in c).replace('{f300}','\n')
if __name__=='__main__':
    os.makedirs(R+'/work/source/script',exist_ok=True); tot=0
    for f in FILES:
        d,n,rec=load(T+'/%s.ftx'%f); end=0x30+2*n; ends=sorted((x,q) for x,c,q in rec.values()); gaps=[]
        pos=ends[0][0]
        for x,q in ends:
            if x>pos: gaps.append((hex(pos),hex(x)))
            pos=max(pos,q)
        import collections
        ctl=collections.Counter(v for x,c,q in rec.values() for v in c if v>=960)
        print(f,'slots',n,'table end',hex(end),'first',hex(ends[0][0]),'records',len(rec),'unique',len(set(x for x,_ in ends)),'end',hex(pos),hex(len(d)),'gaps',gaps[:5],{hex(k):v for k,v in sorted(ctl.items())}); tot+=len(rec)
        json.dump({'%s.%04d'%(f,i):show(c) for i,(x,c,q) in rec.items()},open(R+'/work/source/script/%s.json'%f,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    print('total',tot)
