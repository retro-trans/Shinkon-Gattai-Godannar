"""Build the English disc.   py -3.11 tools/build.py [VERSION]   -> work/output/Godannar_EN_v<VERSION>.bin/.cue
Every file keeps its sector position and sector count, so nothing else on the disc moves."""
import struct,sys,os,shutil,glob,hashlib,json
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pac,repack,text,font,ftx,movsub
from afs import AFS
from psxwrite import Writer
from psxdisc import Disc
R=pac.R; S=pac.SRC; ORIG=R+'/Shinkon Gattai Godannar!! (Japan).bin'
VER='0.1.1'
LBA={'BOOT.PAC':24,'DATA.AFS':1880,'SFD.AFS':183424,'SLPS_203.80':263693}
nop=0
PATCH=[ # address, original word, new word, why
 (0x1a371c,0x84830050,0x2403fffc,'text: letter spacing -4 at every site (the font stores advance + 4)'),
 (0x1a3864,0x84980050,0x2418fffc,'text: same spacing when a line is measured for centring'),
 (0x1c7eb4,0x24050004,0x24050002,'story text: 2 frames per letter instead of 4 (English needs about twice the letters)'),
]
def gfx():
    """{member file name: (sha1 of the original decoded data, new decoded data)} from work/gfx/out"""
    o={}
    for p in glob.glob(R+'/work/gfx/out/*'):
        n=os.path.basename(p); o[n]=open(p,'rb').read()
    if not o: sys.exit('No redrawn textures: run tools/gfx.py first')
    return o
def edits():
    E={f+'.ftz':text.build(f) for f in ftx.FILES}
    for f,(b,e) in E.items(): assert not e,(f,e)
    E={f:b for f,(b,e) in E.items()}; E['font.fnz']=movsub.patchfont(font.build()); G=gfx()
    assert not set(G)&set(E); E.update(G)
    for n,p in(('icon.sys','mcard.pac/icon.sys'),('mcard.paz','BOOT.PAC/system.pac/vs_demo.pac/mcard.paz.un')): E[n]=savetitle(open(S+'/pac/'+p,'rb').read())
    return E
def savetitle(d):
    """title of the save file in the console's memory card browser (32 bytes, full-width letters only)"""
    i=d.index(b'PS2D')+0xc0; t=''.join(chr(ord(c)+0xfee0) for c in 'Godannar!!').ljust(16,'\u3000').encode('cp932'); assert len(t)==32 and d[i+32]==0 and d.count(b'PS2D')==1
    return d[:i]+t+d[i+32:]
def one(j):
    """edits only, no attempt to fit"""
    nm,d,E=j; ed={p:E[p.split('/')[-1]] for p,k,m in pac.walk(d) if p.split('/')[-1] in E}
    if not ed: return nm,None,ed
    return nm,repack.tree(d,ed),ed
def build(ver=VER,out=None):
    out=out or R+'/work/output/Godannar_EN_v%s.bin'%ver; os.makedirs(os.path.dirname(out),exist_ok=True)
    E=edits(); a=AFS(S+'/disc/DATA.AFS'); up=lambda z:(z+2047)//2048*2048
    J=[(a.names[i],a.get(i),E) for i in range(len(a.e)) if a.get(i,4)==b'add\0']
    with Pool(8) as P: res={n:(r,ed) for n,r,ed in P.map(one,J,chunksize=1)}
    # layout: CRI's loader derives positions from the sizes, so entries stay contiguous.  A PAC that grows is paid for by re-encoding the next one.
    new=[]; debt=0; xt=0; moved=0
    for i,(o,z) in enumerate(a.e):
        n=a.names[i]; d=a.get(i); k=up(z)//2048; r,ed=res.get(n,(None,{}))
        if n in res and (r is not None or debt) and len(r if r is not None else d)>(k-debt)*2048:
            r,x=repack.repack(d,ed,(k-debt)*2048,strict=False); xt+=x
        if r is None: r=d
        want=k-debt; have=up(len(r))//2048
        if have<want: r=r.ljust((want-1)*2048+1,b'\0')      # keep the sector count
        debt+=up(len(r))//2048-k; moved+=debt!=0; new.append(r)
    assert debt==0,debt; chg=[a.names[i] for i in range(len(new)) if new[i]!=a.get(i)]
    print(len(chg),'PACs changed,',sum(len(e) for _,e in res.values()),'members,',xt,'extra members re-encoded,',moved,'entries moved')
    shutil.copyfile(ORIG,out+'.tmp'); w=Writer(out+'.tmp'); dv=Disc(ORIG)
    # DATA.AFS: entries in place, sizes in its header
    H=bytearray(dv.read(LBA['DATA.AFS'],up(8+8*len(a.e)))); boot=open(S+'/disc/BOOT.PAC','rb').read(); tbl=bytearray(next(m for p,k,m in pac.walk(boot) if p=='data.tbl'))
    T={tbl[24+32*i:48+32*i].split(b'\0')[0].decode():16+32*i for i in range(struct.unpack_from('<I',tbl,4)[0])}
    p0=a.e[0][0]; pos=p0; end=a.e[-1][0]+up(a.e[-1][1]); old=dv.read(LBA['DATA.AFS'],end); img=bytearray(old)
    for i,(o,z) in enumerate(a.e):
        n=a.names[i]; assert o%2048==0 and struct.unpack_from('<I',tbl,T[n])[0]==z,(n,z); r=new[i]
        img[pos:pos+up(len(r))]=r.ljust(up(len(r)),b'\0'); struct.pack_into('<2I',H,8+8*i,pos,len(r)); struct.pack_into('<I',tbl,T[n],len(r)); pos+=up(len(r))
    assert pos==end
    w.replace(LBA['DATA.AFS'],{q:bytes(img[q*2048:q*2048+2048]) for q in range(p0//2048,end//2048) if img[q*2048:q*2048+2048]!=old[q*2048:q*2048+2048]})
    w.replace(LBA['DATA.AFS'],{q:bytes(H[q*2048:q*2048+2048]) for q in range(len(H)//2048)})
    b,x=repack.repack(boot,{**{p:E[p.split('/')[-1]] for p,k,m in pac.walk(boot) if p.split('/')[-1] in E},'data.tbl':bytes(tbl)},len(boot))
    assert len(b)==len(boot); print('BOOT.PAC extra',x)
    w.replace(LBA['BOOT.PAC'],{q:b[q*2048:q*2048+2048] for q in range(len(b)//2048) if b[q*2048:q*2048+2048]!=boot[q*2048:q*2048+2048]})
    elf=bytearray(open(S+'/disc/SLPS_203.80','rb').read()); e0=bytes(elf)
    for ad,ow,nw,why in PATCH: f=ad-0x100000+0x80; assert struct.unpack_from('<I',elf,f)[0]==ow,hex(ad); struct.pack_into('<I',elf,f,nw)
    elf=movsub.patchelf(elf); elfsize(w,dv,len(e0),len(elf)); e1=bytes(elf).ljust(up(len(elf)),b'\0'); e0=e0.ljust(len(e1),b'\0')
    w.replace(LBA['SLPS_203.80'],{q:e1[q*2048:q*2048+2048] for q in range(len(e1)//2048) if e1[q*2048:q*2048+2048]!=e0[q*2048:q*2048+2048]})
    w.f.close(); os.replace(out+'.tmp',out)
    open(out[:-4]+'.cue','w',newline='\r\n').write('FILE "%s" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'%os.path.basename(out)); print(out); return out
def elfsize(w,dv,old,new):
    """the executable now fills its last sector: update its size in the root directory (same sector count)"""
    r=struct.unpack_from('<I',dv.read(16,2048),158)[0]; d=bytearray(dv.read(r,2048)); i=d.index(b'SLPS_203.80;1')-33
    assert struct.unpack_from('<I',d,i+10)[0]==old and up(old)==up(new); struct.pack_into('<I',d,i+10,new); struct.pack_into('>I',d,i+14,new); w.replace(r,{0:bytes(d)})
def up(z): return (z+2047)//2048*2048
if __name__=='__main__': build(*(sys.argv[1:2] or [VER]))
