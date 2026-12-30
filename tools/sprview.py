"""Cells of a sprite file.  py -3.11 tools/sprview.py FILE.spz.un ATLAS [OUT.png]
Lists every distinct source rectangle taken from ATLAS (with palette, use count, sprite numbers, drawn size) and draws a labelled sheet."""
import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import spr,tm2
import numpy as np
from PIL import Image,ImageDraw
def tex0(t): return dict(tbp=t&0x3fff,psm=t>>20&63,tw=1<<(t>>26&15),th=1<<(t>>30&15),csa=t>>56&31)
def key(p): t=tex0(p.tex0); return t['psm'],t['tbp'],t['tw'],t['th']
def dims(folder,n):
    p=folder+'/'+n.replace('.tm2','.tmz.un')
    if not os.path.exists(p): return None
    H=tm2.head(open(p,'rb').read()); P=lambda v:max(8,1<<(v-1).bit_length()); return {4:0x14,5:0x13,3:0,2:1,1:2}[H['it']],P(H['w']),P(H['h'])
def assign(s,folder):
    """{sprite: {key: texture name}}"""
    D={n:dims(folder,n) for n in s.tex}; learn=collections.defaultdict(set); R={}
    S=[i for i in range(s.n) if s.parts(i)]
    for i in S:
        L=s.texlist(i); K={key(p) for p in s.parts(i)}
        if len(L)==1 and len(K)==1: learn[next(iter(K))].add(s.tex[L[0]]); R[i]={next(iter(K)):s.tex[L[0]]}
    for i in S:
        if i in R: continue
        L=[s.tex[j] for j in s.texlist(i)]; K=[]; m={}
        for p in s.parts(i):
            if key(p) not in K: K.append(key(p))
        for k in K:
            c=[n for n in L if n in learn[k]] or [n for n in L if D[n] and D[n]==(k[0],k[2],k[3])] or [n for n in L if D[n] is None]
            m[k]=c[0] if len(c)==1 else tuple(c)
        for _ in range(3):   # eliminate
            done={v for v in m.values() if isinstance(v,str)}
            for k,v in m.items():
                if not isinstance(v,str):
                    r=[n for n in v if n not in done]
                    if len(r)==1: m[k]=r[0]
        R[i]=m
    return R
def cells(s,A,name):
    C=collections.OrderedDict()
    for i in A:
        for p in s.parts(i):
            n=A[i].get(key(p))
            if n==name or (not isinstance(n,str) and name in n): C.setdefault((p.u0,p.v0,p.u1,p.v1),[]).append((i,p))
    return C
if __name__=='__main__':
    f,n=sys.argv[1:3]; s=spr.Spr(open(f,'rb').read()); d=os.path.dirname(f); A=assign(s,d); print('unresolved',[(i,k,v) for i,m in A.items() for k,v in m.items() if not isinstance(v,str)][:6])
    C=cells(s,A,n+'.tm2'); t=open(d+'/'+n+'.tmz.un','rb').read(); H=tm2.head(t); X=tm2.idx(t,H); im=[]
    for r in sorted(C,key=lambda r:(r[1],r[0])):
        L=C[r]; pals=collections.Counter(tex0(p.tex0)['csa'] for _,p in L); sz={(p.x1-p.x0,p.y1-p.y0) for _,p in L}
        print('uv %g,%g..%g,%g %gx%g'%(*r,r[2]-r[0],r[3]-r[1]),'pal',dict(pals),'sprites',sorted({i for i,_ in L})[:14],'size',list(sz)[:4],'flip',sorted({p.pal for _,p in L})[:5]); im.append((r,pals.most_common(1)[0][0]))
    if len(sys.argv)>3:
        W=Image.new('RGB',(1100,3000),(70,90,130)); D=ImageDraw.Draw(W); x=y=0; hm=0
        for (a,b,c,e),k in im:
            q=tm2.pal(t,H,k)[X[int(b):int(e),int(a):int(c)]]; q=q.copy(); q[...,3]=np.minimum(q[...,3].astype(int)*2,255); q=Image.fromarray(q); q=q.resize((q.width*2,q.height*2),0)
            if x+q.width>1090: x=0; y+=hm+14; hm=0
            W.paste(q,(x,y+11),q); D.text((x,y),'%d,%d p%d'%(a,b,k),fill='yellow'); x+=max(q.width,60)+8; hm=max(hm,q.height)
        W.crop((0,0,1100,y+hm+16)).save(sys.argv[3])
