"""TIM2 textures.  py -3.11 tools/tm2.py -> work/source/png/<name>.png for each distinct texture, index in work/source/textures.json"""
import struct,os,sys,json,hashlib,collections
import numpy as np
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def head(d,o=0):
    assert d[o:o+4]==b'TIM2'; ver,fmt,n=d[o+4],d[o+5],struct.unpack_from('<H',d,o+6)[0]
    p=o+(0x80 if fmt else 0x10); tot,cl,im,hs,cc,pf,mm,ct,it,w,h=struct.unpack_from('<IIIHHBBBBHH',d,p)
    return dict(n=n,p=p,tot=tot,clut=cl,img=im,hs=hs,cc=cc,mm=mm,ct=ct,it=it,w=w,h=h,ip=p+hs,cp=p+hs+im)
def pal(d,H,k=0):
    """palette k as (N,4) RGBA, GS alpha scaled to 0..255, CSM1 order undone"""
    if H['it']==4 and H['clut']==1024 and H['ct']&0x3f==3 and not H['ct']&0x80:   # sixteen palettes stored as one swizzled 256-colour table
        c=np.frombuffer(d[H['cp']:H['cp']+1024],np.uint8).reshape(8,4,8,4)[:,[0,2,1,3]].reshape(16,16,4); return c[k].copy()
    N={4:16,5:256}[H['it']]; t=H['ct']&0x3f; bp={1:2,2:3,3:4}[t]; o=H['cp']+k*N*bp
    if bp==4: c=np.frombuffer(d[o:o+N*4],np.uint8).reshape(-1,4).copy()
    else:
        v=np.frombuffer(d[o:o+N*2],'<u2'); c=np.stack([(v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3,(v>>15)*128],1).astype(np.uint8)
    if N==256 and not H['ct']&0x80: c=c.reshape(8,4,8,4)[:,[0,2,1,3]].reshape(256,4)
    return c
def idx(d,H):
    w,h=H['w'],H['h']; b=np.frombuffer(d[H['ip']:H['ip']+H['img']],np.uint8)
    if H['it']==4: b=np.stack([b&15,b>>4],1).ravel()
    return b[:w*h].reshape(h,w)
def rgba(d,k=0):
    H=head(d); w,h=H['w'],H['h']
    if H['it'] in(4,5): a=pal(d,H,k)[idx(d,H)]
    elif H['it']==3: a=np.frombuffer(d[H['ip']:H['ip']+w*h*4],np.uint8).reshape(h,w,4).copy()
    elif H['it']==2: a=np.dstack([np.frombuffer(d[H['ip']:H['ip']+w*h*3],np.uint8).reshape(h,w,3),np.full((h,w),128,np.uint8)])
    else: v=np.frombuffer(d[H['ip']:H['ip']+w*h*2],'<u2').reshape(h,w); a=np.dstack([(v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3,(v>>15)*128]).astype(np.uint8)
    a=a.copy(); a[...,3]=np.minimum(a[...,3].astype(int)*2,255); return a
if __name__=='__main__':
    P=R+'/work/source/pac'; out=R+'/work/source/png'; os.makedirs(out,exist_ok=True); T={}
    for r,_,fs in os.walk(P):
        for f in fs:
            if not f.endswith('.tmz.un'): continue
            p=os.path.join(r,f); d=open(p,'rb').read(); h=hashlib.md5(d).hexdigest(); n=f[:-7]
            T.setdefault((n,h),[d,[]])[1].append(os.path.relpath(p,P).replace('\\','/')[:-3])
    names=collections.Counter(n for n,_ in T); J={}
    from multiprocessing.dummy import Pool
    def do(it):
        (n,h),(d,w)=it; key=n if names[n]==1 else n+'_'+h[:4]; H=head(d)
        Image.fromarray(rgba(d)).save(out+'/%s.png'%key); J[key]=dict(w=H['w'],h=H['h'],it=H['it'],pals=H['clut']//(({1:2,2:3,3:4}.get(H['ct']&63,4))*{4:16,5:256}.get(H['it'],1)) if H['clut'] else 0,mm=H['mm'],n=H['n'],where=w)
    with Pool(8) as q: q.map(do,T.items())
    json.dump(J,open(R+'/work/source/textures.json','w'),indent=0,sort_keys=True)
    print(len(J)); print([k for k,v in J.items() if v['mm']>1 or v['n']>1]); print({k:(v['w'],v['h'],v['it'],v['pals'],len(v['where'])) for k,v in sorted(J.items()) if not k.startswith(('rb','ch','map','bg'))})
