"""English text -> FTXT.   py -3.11 tools/text.py  : check every file and print a report
work/translation/en/<file>.txt : "ID text", '|' = forced line break, {xxxx} = control code. The speaker code {fcNN} is taken from the source record.
Lines are wrapped with the widths of the converted font; the smallest number of lines is used and their lengths are balanced."""
import struct,sys,os,re,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ftx,font
R=ftx.R; EN=R+'/work/translation/en'
#      box width, glyph buffer, lines shown, wrap automatically
BOX={'story00':(402,512,2,1),'story01':(402,512,2,1),'story02':(402,512,2,1),'vs':(402,256,3,1),'minivs':(402,256,3,1),'system':(402,256,5,0),'sample':(402,256,6,0)}
G=None
def W(s):
    global G
    G=G or font.Game(); return G.width(re.sub(r'\{[0-9a-f]{4}\}','',s))
def wrap(s,box):
    """balanced wrap; every line <= box"""
    w=s.split(' '); n=len(w); ok=lambda i,j:W(' '.join(w[i:j]))
    L=[[ok(i,j) if j>i else 0 for j in range(n+1)] for i in range(n)]
    best=[(0,0,0)]+[None]*n                          # lines, cost, start
    for j in range(1,n+1):
        for i in range(j):
            if L[i][j]<=box and best[i]:
                c=(best[i][0]+1,best[i][1]+(box-L[i][j])**2+(4000 if j<n and re.search(r'(^| )(a|an|the|to|of|my|your|I|and|in|on)$',' '.join(w[i:j])) else 0),i)
                if best[j] is None or c[:2]<best[j][:2]: best[j]=c
    assert best[n],s
    out=[]; j=n
    while j: i=best[j][2]; out.append(' '.join(w[i:j])); j=i
    return out[::-1]
def read(f):
    d={}
    for l in open(EN+'/%s.txt'%f,encoding='utf8'):
        l=l.rstrip('\n')
        if l: k,t=int(l[:4]),l[5:]; assert k not in d,(f,k); d[k]=t
    return d
def lines(f,t):
    box,_,_,auto=BOX[f]
    out=[]
    for p in t.split('|'): out+=wrap(p,box) if auto and p.strip() else [p or ' ']
    return out
def encode(s):
    o=[]
    for m in re.finditer(r'\{([0-9a-f]{4})\}|(.)',s): o.append(int(m[1],16) if m[1] else font.SLOT[m[2]])
    return o
def build(f,rep=None):
    d,n,rec=ftx.load(ftx.T+'/%s.ftx'%f); en=read(f); err=[]
    if set(en)!=set(rec): err.append('ids: missing %s extra %s'%(sorted(set(rec)-set(en))[:9],sorted(set(en)-set(rec))[:9]))
    box,cap,shown,_=BOX[f]; body=bytearray(); ptr=[0]*n; base=0x30+2*n
    first=min(x for x,_,_ in rec.values()); assert first>=base
    for i in sorted(rec):
        L=lines(f,en[i]); src=rec[i][1]; sp=[v for v in src if v>>8==0xfc]
        t=lambda c:sorted(v for v in c if v>=960 and v>>8 not in(0xfc,0xf3))
        c=[]
        for q,l in enumerate(L): c+=([0xf300] if q else [])+encode(l)
        assert src[:len(sp)]==sp; c=sp+c
        if t(c)!=t(src): err.append('%s.%04d tokens %s != %s'%(f,i,[hex(x) for x in t(c)],[hex(x) for x in t(src)]))
        vis=sum(v<960 for v in c)
        if vis>cap: err.append('%s.%04d %d glyphs > %d'%(f,i,vis,cap))
        for l in L:
            if W(l)>406: err.append('%s.%04d wide %d'%(f,i,W(l)))
        if len(L)>(shown if f in('vs','minivs','system','sample') else 4): err.append('%s.%04d %d lines'%(f,i,len(L)))
        ptr[i]=first+len(body); body+=struct.pack('<%dH'%(len(c)+1),*c,0xffff)
        if rep is not None: rep.append((f,i,len(L),max(W(l) for l in L),vis,sum(v<960 for v in src)))
    assert first+len(body)<=0x10000,(f,hex(first+len(body)))
    return bytes(d[:0x30]+struct.pack('<%dH'%n,*ptr)+d[base:first]+body),err
def back(b):
    """decode a built file to {id: text}"""
    inv={v:k for k,v in font.SLOT.items()}; n=struct.unpack_from('<I',b,12)[0]; o={}
    for i,p in enumerate(struct.unpack_from('<%dH'%n,b,0x30)):
        if not p: continue
        s=''
        while True:
            v=struct.unpack_from('<H',b,p)[0]; p+=2
            if v==0xffff: break
            s+=inv[v] if v<960 else '\n' if v==0xf300 else '{%04x}'%v
        o[i]=s
    return o
if __name__=='__main__':
    import collections
    rep=[]; bad=0
    for f in ftx.FILES:
        b,e=build(f,rep); bad+=len(e); [print('  !',x) for x in e]
        bk=back(b); en=read(f); norm=lambda s:re.sub(r'\s+',' ',re.sub(r'\{fc..\}','',s).replace('|',' ')).strip()
        dif=[i for i in en if norm(bk[i])!=norm(en[i])]; r=[x for x in rep if x[0]==f]
        print(f,len(en),'records',hex(len(b)),'was',hex(os.path.getsize(ftx.T+'/%s.ftx'%f)),'lines',dict(sorted(collections.Counter(x[2] for x in r).items())),'widest',max(x[3] for x in r),'most glyphs',max(x[4] for x in r),'reread diff',dif[:5])
    print('problems',bad,'glyphs EN/JP %.2f'%(sum(x[4] for x in rep)/sum(x[5] for x in rep)))
