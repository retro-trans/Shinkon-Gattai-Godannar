"""Redraw every texture that contains Japanese.   py -3.11 tools/gfx.py  -> work/gfx/out/<member>, previews in work/gfx/preview"""
import glob
from gfxlib import *
D=P+'/d_title.pac/'; Q=P+'/system.pac/system.pac/'; WHITE=(1,1,1); BLACK=(0,0,0)
def label(cov,pal,r=1.4,soft=.6,fill=WHITE,edge=BLACK,ea=1.):
    """white letters, dark soft outline"""
    im=np.zeros(cov.shape+(4,)); o=grow(cov,r); o=np.maximum(o,blur(o,soft)) if soft else o
    im=over(im,edge,o*ea); im=over(im,fill,np.clip(cov*1.1,0,1)); return quant(im,pal)
def relabel(tex,sheets,jobs,skip=(),k=0,keep_extra=(),area=None,ignore=(),at=None,**st):
    """jobs: [(old uv, cell w, cell h, fit() options, move options, text)]"""
    olds=[j[0] for j in jobs]; keep=list(keep_extra); C=[]
    for sh in sheets:
        c=sh.cells(tex.name.replace('.tmz','.tm2'),skip); C.append(c); keep+=[r for r in c if r not in olds and r not in ignore]
    img=[]
    for old,w,h,fo,mo,t in jobs:
        cov=fit(t,w,h,**fo) if t else None; img.append(label(cov,tex.pal(k),**st) if t else None)
    I=[i for i,j in enumerate(jobs) if j[5]]; pos=pack(tex,keep,[(jobs[i][1],jobs[i][2]) for i in I],area,at)
    for i,(x,y) in zip(I,pos):
        tex.put(x,y,img[i]); old,w,h,fo,mo,t=jobs[i]; n=0
        for c,sh in zip(C,sheets):
            if old in c: sh.move(c[old],(x,y,x+w,y+h),**mo); n+=1
        assert n,(t,old)
    for i,j in enumerate(jobs):
        if not j[5]:
            for c,sh in zip(C,sheets):
                if j[0] in c: sh.move(c[j[0]],(0,0,1,1),hide=True)
def width(t,**k):
    """natural cell width of a label"""
    f={**dict(face=RC,size=18,sx=.88,shear=0,track=0,wght=900),**{a:b for a,b in k.items() if a in('face','size','sx','shear','track','wght')}}
    return max(ink(line(l,**f)[0])[2]-ink(line(l,**f)[0])[0] for l in t.split('|'))
def menus():
    m=Sheet(D+'menu0.spz.un'); ss=Sheet(D+'ssel_0.spz.un'); MOCK=(1,2)     # sprites 1 and 2 are unused layout sketches (they point at an older arrangement of the atlas)
    # option names
    t=Tex(D+'menu_contents0.tmz.un'); o=dict(size=19,align='l',m=3); J=[]
    for uv,s in (((4,4,92,24),'Difficulty'),((96,4,136,24),'Vibration'),((140,4,244,24),'3D Cut-Ins'),((4,28,60,48),'Light Attack'),((64,28,120,48),'Medium Attack'),((124,28,180,48),'Heavy Attack'),
        ((184,28,252,48),'Sound'),((4,52,88,72),'BGM Volume'),((92,52,180,72),'SFX Volume'),((184,52,252,72),'Jump'),((4,76,100,96),'Voice Volume'),((104,76,156,96),'Guard'),((160,76,244,96),'Pilot Helmets'),
        ((4,100,76,120),'Switch Target'),((80,100,184,120),'Screen Position'),((4,124,76,144),'Controls')):
        J.append((uv,min(150,width(s,**o)+7),20,o,dict(anchor='l'),s))
    # sprite 34 is a two-line version of the screen position title built from four pieces, 117-122 are the right-aligned player 2 names
    c=m.cells('menu_contents0.tm2',MOCK); two=[(80,100,144,120),(248,124,255,144),(244,76,252,96),(152,100,184,120)]
    J.append((two[0],76,36,dict(size=18,lead=17),dict(anchor='c',dx=3,dy=9),'Screen|Position'));  J+=[(r,1,1,{},{},'') for r in two[1:]]
    relabel(t,[m],J,skip=MOCK,area=[(0,0,256,186)]); t.save()
    for i in range(117,124):
        for p in m.s.parts(i): d=243-p.x1; m.s.setrect(p.pos,x0=p.x0+d,x1=p.x1+d); m.bbox(i)
    # controls title (sprite 33 centred, 61 left): both use the same picture
    for p in m.s.parts(33): w=p.x1-p.x0; m.s.setrect(p.pos,x0=-w//2,x1=-w//2+w)
    # main menu hexagons (also the stage select header)
    t=Tex(D+'menu_contents1.tmz.un'); two=dict(size=18,lead=16.5); one=dict(size=18); J=[]
    for uv,w,h,f,s in (((4,28,68,52),60,36,two,'Tale of|Love'),((72,28,136,52),60,36,two,'Tale of|Sorrow'),((140,28,176,52),49,19,one,'Versus'),((180,28,244,52),58,36,two,'Co-op|Versus'),((4,56,40,80),64,19,one,'Options'),
        ((44,56,120,80),62,19,one,'Survival'),((124,56,196,80),66,19,one,'Ranking'),((4,84,52,128),46,38,two,'Save|Load'),((56,84,112,128),76,36,two,'After-School|Battle')):
        J.append((uv,w,h,f,{},s))
    relabel(t,[m,ss],J,k=1,area=[(0,26,198,83),(0,83,114,131),(106,190,158,255)],ignore=[(4,60,76,88),(4,88,96,140)],at=[(0,26),(61,26),(107,230),(122,26),(0,64),(65,64),(129,64),(107,191),(0,84)]); t.save()
    # one-line explanations under the menu
    t=Tex(D+'menu_contents2.tmz.un'); o=dict(face=NS,size=20,sx=.86,shear=.2,align='l',m=4,wght=800); J=[]
    for uv,s in (((4,4,292,36),"The love story of Goh and Anna"),((4,40,312,72),"The sorrowful story of Ken and Lou"),((4,76,320,108),"When class lets out, school is a battlefield!?"),((324,76,508,108),"A battle without end..."),
        ((4,112,236,144),"A no-holds-barred one-on-one battle"),((240,112,376,144),"Rankings"),((4,148,300,180),"Team up with a friend! Time attack"),((304,148,488,180),"Save and load"),
        ((376,4,508,36),''),((4,184,184,216),"Yikes! An all-girl Mini-Robo tournament"),((4,220,164,252),"Game settings")):
        J.append((uv,min(400,width(s,**o)+9) if s else 1,28,o,dict(anchor='l'),s))
    relabel(t,[m],J,skip=MOCK,area=[(0,0,512,202),(0,202,190,256)],r=2,soft=.8); t.save()
    # stage titles
    t=Tex(D+'menu_stagettl0.tmz.un'); o=dict(size=19,align='l',m=3); J=[]
    A=['Godannar, Move Out!','Our First Joint Effort!?','Cosmo Base Destroyed','Max Awakens','Mock Battle: Genesister','Menage Zero','The Jet-Black Sword','Go Okusaer, Move Out!','Mock Battle: G-Gunner',"Goddiner's Rampage",'To Each Their Choice','Twin Drive Mode','Assault','Berserk Nightmare','In God and Daughter\'s Name']
    B=['Hold Those Grips Tight!','Teach Me to Pilot!','Meeting Ken','Choosing Vengeance','Days of Battle','The One Who Grants Power','No Reason to Refuse!','No One Gets in My Way!','The Way I Believe In','The Day of Vengeance','True Power','Then We Bring Them Down','Slowed Down','Kouji Returns!','The End of a Tragedy']
    C=ss.cells('menu_stagettl0.tm2')
    for y,(x0,L) in ((y,q) for q in ((4,A),(192,B)) for y in range(15)):
        uv=next(r for r in C if r[0]==x0 and r[1]==4+24*y); s=L[y]; J.append((uv,min(178,width(s,**o)+7),24,o,dict(anchor='l'),s))
    relabel(t,[ss],J); t.save(); m.save(); ss.save()
def names():
    s=Sheet(Q+'vs_demo.pac/dm_msgwin0.spz.un'); t=Tex(Q+'vs_demo.pac/dm_msgwin1.tmz.un'); C=s.cells('dm_msgwin1.tm2'); by={i:r for r,L in C.items() for i,_ in L if i>=10}
    N='Goh Anna Shizuru Kouji Ekaterina Kukrachyov Shadow Luna Moukaku Shukuyu Knight Ellis Lou Ken Mira Kiriko Kagemaru Tatsuya Max Sakura Kei Hina Priest Konami Momochi Ikeyamada Tsuchida Shimizu'.split()
    o=dict(face=NS,size=19,sx=.84,shear=.2,wght=700); J=[(by[10+i],width(n,**o)+8,24,o,{},n) for i,n in enumerate(N)]
    relabel(t,[s],J,r=1.5); t.save(); s.save()
def inplace():
    """cells whose rectangle stays the same"""
    t=Tex(Q+'gage.pac/gage3.tmz.un'); cov=fit('AREA BORDER',280,36,32,face=NS,sx=1.05,track=1); im=label(cov,t.pal(0),r=2.2,soft=1.2); t.put(4,4,im[:,:140]); t.put(8,40,im[:,140:]); t.save()
    t=Tex(Q+'vs_demo.pac/gage3d_0.tmz.un'); g=lambda c,p,a,b,e,r:quant(over(over(np.zeros(c.shape+(4,)),e,grow(c,r)),grad(*c.shape,a,b,8,c.shape[0]-8),c),t.pal(p))
    t.put(4,184,g(fit('SOUL DRIVE',128,32,24,face=NS,sx=.9,shear=.25),10,(1,.95,.3),(1,.6,.1),(.95,.15,.05),2)); t.put(4,220,label(fit('DISABLED',104,32,21,face=NS,sx=.9,wght=800),t.pal(14),r=1.6)); t.save()
    t=Tex(D+'psel_txt0.tmz.un'); c=fit('UNAVAILABLE',152,40,30,face=NS,sx=.9,minsx=.5); im=over(np.zeros(c.shape+(4,)),BLACK,grow(c,2.2)); t.put(4,196,quant(over(im,(1,.6,.2),c),t.pal(10))); t.save()
def psel_demo():
    d=P+'/st01_01b.pac/demo_st01.pac/'; t=Tex(d+'st_psel_0.tmz.un'); s=Sheet(d+'st_psel_0.spz.un'); C=s.cells('st_psel_0.tm2')
    cov=fit('Select a machine to pilot.',248,24,21,face=RC,sx=.95); t.x[56:80,4:252]=0; t.x[84:108,124:168]=0; t.put(4,56,label(cov,t.pal(1)))
    ps=C[(4,56,252,80)]; tail=C[(124,84,168,108)]
    for (i,p),(j,q) in zip(ps,tail): dx=(q.x1-p.x0-248)/2; s.s.setrect(p.pos,x0=p.x0+dx,x1=p.x1+dx); s.s.setrect(q.pos,x1=q.x0,y1=q.y0)
    for y,w,n in ((156,104,'Go Okusaer'),(176,108,'Godannar'),(196,104,'Neo Okusaer'),(216,136,'Blade Gainer'),(236,120,'Cosmo Diver')):
        t.put(4,y,label(fit(n,w,16,14,face=NS,sx=1.05,shear=.25,track=.3),t.pal(1),r=1.2,soft=.4))
    t.save(); s.save()
ROBOTS={'01':'Godannar','02':'Neo|Okusaer','03':'Go|Okusaer','04':'Godannar|TWIN DRIVE MODE','05':'Godannar|TWIN DRIVE MODE','06':'Core|Gunner','07':'G-Gunner','08':'Volspina','09':'Genesister','10':'Goddiner','11':'Dragliner','12':'Cosmo|Diver','13':'Blade|Gainer','14':'Blade Gainer|TWIN DRIVE MODE','15':'Neo|Okusaer','19':'Mini-Robo','20':'Mini-Robo'}
def robots():
    """big slanted names on the character select pictures: drawn in the empty corner right of the robot picture"""
    for k,n in ROBOTS.items():
        t=Tex(D+'psel_rb%s.tmz.un'%k); s=Sheet(D+'psel_rb%s.spz.un'%k); old=[p for p in s.s.parts(3)]; H=t.x.shape[0]
        X0,Y0,X1,Y1=min(p.x0 for p in old),min(p.y0 for p in old),max(p.x1 for p in old),max(p.y1 for p in old); L=n.split('|'); small=L[-1]=='TWIN DRIVE MODE'
        for p in old: t.x[int(p.v0):int(p.v1),int(p.u0):int(p.u1)]=t.x[2,400]
        box=[(368,4,508,70),(368,74,508,140)] if len(L)>1 else [(368,4,508,70)]; assert (t.x[4:204,368:508]==t.x[4,400]).all(),k
        # one line inside the black band, as in the Japanese picture: every word is its own cell on a common sloped baseline
        RISE=.16; room=max(X1-X0,226); size=29; sx=1.0
        while True:
            cells=[]
            for i,l in enumerate(L):
                tw=small and i==1; z=size*.55 if tw else size; g,b=line(l,NS,z,sx,.3,0,900,RISE); a=ink(g)
                cells.append((g[a[1]:a[3],a[0]:a[2]],b-RISE*(a[0]-z*.5)-a[1]))
            gap=0 if len(L)==1 else 7 if small else 5; tot=sum(g.shape[1] for g,_ in cells)+gap
            if tot<=room and max(g.shape[1] for g,_ in cells)<=138: break
            if sx>.82: sx*=.98
            else: size-=1
        # screen position: same centre as the Japanese name; the capitals are centred on the slope through that point
        cx,cy=(X0+X1)/2,(Y0+Y1)/2; x=cx-tot/2; cap=size*.733; print('%s %-26s size %d x%.2f width %d of %d'%(k,n,size,sx,tot,X1-X0)); at=[]
        for i,(g,b) in enumerate(cells):
            h,w=g.shape; assert w<=139 and h<=65,(k,g.shape); c=np.zeros((66,140)); c[:h,:w]=g; im=over(np.zeros(c.shape+(4,)),WHITE,c)
            t.put(box[i][0],box[i][1],quant(im,t.pal(0))); at.append((round(x),round(cy+cap/2-RISE*(x-cx)-b),box[i][0],box[i][1],w+1,h+1)); x+=w+gap
        for i,p in enumerate(old):
            if i>=len(at): s.s.setrect(p.pos,x1=p.x0,y1=p.y0); continue
            x,y,u,v,w,h=at[i]; s.s.setrect(p.pos,x0=x,y0=y,x1=x+w,y1=y+h,u0=u,v0=v,u1=u+w,v1=v+h)
        s.bbox(3); t.save(); s.save()
PLATES=[['Godannar','Neo Okusaer','Go Okusaer','Godannar|Twin Drive Mode','Godannar|Twin Drive Mode','Core Gunner','G-Gunner','Volspina','Genesister'],['Goddiner','Dragliner','Cosmo Diver','Blade Gainer','Blade Gainer|Twin Drive Mode','Neo Okusaer (Mira)',"Anna's Mini-Robo","Anna's Mini-Robo","Lou's Mini-Robo"]]
OLDW=[[118,122,118,136,136,122,104,140,140],[118,130,136,152,152,188,158,158,160]]     # width of the Japanese name on each plate
def rgba01(t,k=0): a=t.pal(k)[t.x].astype(float); a[...,3]=np.minimum(a[...,3]/128,1); a[...,:3]/=255; return a
def plates():
    import cv2
    t=Tex(D+'psel_hex0.tmz.un'); A=rgba01(t); pal=t.pal(0)
    for c,L in enumerate(PLATES):
        for r,n in enumerate(L):
            x,y=4+228*c,4+52*r; N=n.split('|'); w=200; h=32 if len(N)>1 else 24; reg=A[y+2:y+2+h,x+14:x+14+w].copy()
            rgb=(reg[...,:3]*255).astype(np.uint8); m=((rgb.min(-1)>105)&(reg[...,3]>.9)).astype(np.uint8)
            m[:,:4]=0; limit=np.zeros_like(m); limit[2:,:OLDW[c][r]]=1; m&=limit; m=cv2.dilate(m,np.ones((5,5),np.uint8))&limit
            m[reg[...,3]<.9]=0; clean=cv2.inpaint(rgb,m*255,5,cv2.INPAINT_NS).astype(float)/255; im=np.dstack([clean,reg[...,3]])
            cov=np.zeros((h,w)); g=fit(N[0],w,22,17,face=NS,sx=.92,shear=.2,align='l',m=8); cov[:22]=g
            if len(N)>1: cov[17:32]=np.maximum(cov[17:32],fit(N[1],w,15,11.5,face=NS,sx=.95,shear=.2,align='l',m=8))
            glow=np.clip(blur(grow(cov,3),2)*1.5,0,1); im=over(im,(.23,.12,.45),glow*.95); im=over(im,(1,1,1),cov); im[...,3]=reg[...,3]
            q=quant(im,pal,[i for i in range(256) if pal[i,3]>=0x7e]); o=t.x[y+2:y+2+h,x+14:x+14+w]; ch=(m>0)|(glow>.05)|(cov>.02); ch&=reg[...,3]>.9; o[ch]=q[ch]
    t.save()
def afterschool():
    """logo of the after-school mode: four pieces of one 372 x 236 picture"""
    s=Sheet(D+'psel_0.spz.un'); t=Tex(D+'psel_houkago2.tmz.un'); A=rgba01(t); parts=s.s.parts(80); X0=min(p.x0 for p in parts); Y0=min(p.y0 for p in parts); W=int(max(p.x1 for p in parts)-X0); H=int(max(p.y1 for p in parts)-Y0)
    old=np.zeros((H,W,4))
    for p in parts: old[int(p.y0-Y0):int(p.y1-Y0),int(p.x0-X0):int(p.x1-X0)]=A[int(p.v0):int(p.v1),int(p.u0):int(p.u1)]
    # new logo: small "AFTER-SCHOOL" above a big fire-filled "BATTLE", same silver frame and black edge
    c1=np.zeros((H,W)); g=fit('AFTER-SCHOOL',216,46,38,face=NS,sx=.9,track=.5,m=2); c1[6:52,22:238]=g
    c2=np.zeros((H,W)); g=fit('BATTLE',272,112,104,face=NS,sx=.92,shear=0,track=1.5,m=6); c2[52:164,6:278]=g
    b=blur(c1+c2,.1); im=np.zeros((H,W,4)); im=over(im,BLACK,np.maximum(grow(c1,4),grow(c2,8.5))); im=over(im,grad(H,W,(.98,.98,.86),(.55,.52,.36),60,165),grow(c2,6)); im=over(im,BLACK,grow(c2,2)); im=over(im,WHITE,c1)
    fire=np.array(Image.fromarray((old[40:168,20:270,:3]*255).astype(np.uint8)).resize((W,H)))/255.; yy,xx=np.mgrid[0:H,0:W]
    n=blur(np.random.RandomState(4).rand(H+80,W+80),9)[40:-40,40:-40]; n=(n-n.min())/(n.max()-n.min()); n=np.clip((n-.5)*2.2+.5,0,1)[...,None]; fire=np.array([1,.42,.02])*(1-n)+np.array([1,.86,.35])*n
    im=over(im,fire,c2); ok=np.zeros((H,W),bool)
    for p in parts: ok[int(p.y0-Y0):int(p.y1-Y0),int(p.x0-X0):int(p.x1-X0)]=True
    assert im[...,3][~ok].max()<.05,('logo leaves its cells',np.argwhere((im[...,3]>.05)&~ok)[[0,-1]])
    q=quant(im,t.pal(0))
    for p in parts: t.put(int(p.u0),int(p.v0),q[int(p.y0-Y0):int(p.y1-Y0),int(p.x0-X0):int(p.x1-X0)])
    t.save()
def credits():
    """eight pages, a 4000 px strip cut every 500 px; rows are 20 px apart"""
    d=glob.glob(P+'/ed_ch02.pac/ending.pac')[0]+'/'; T=[Tex(d+'staff_%d.tmz.un'%k) for k in range(8)]; X=np.zeros((4040,512)); right=0
    for l in open(R+'/work/translation/en/graphics/credits.txt',encoding='utf8'):
        if l[0]=='#': continue
        k,a,b=l.rstrip('\n').split('\t'); y=int(k)*20+25; dot=a[:1]=='\u25a0'
        if dot: X[y-7:y+7,31:45]=1; a=a[1:]
        for t,x,al in ((a.lstrip('~>').strip(),47 if dot else 30+(len(a)-1-len(a[1:].lstrip()))*8 if a[:1]=='>' else 30,'r' if a[:1]=='~' else 'l'),(b,189,'l')):
            if not t: continue
            W=432-x if a[:1]=='>' or t==b or dot else 156; W=min(W,152 if al=='r' else W); g=fit(t,W,24,18,sx=.93,align=al,m=1); X[y-12+20:y+12+20,x:x+W]=np.maximum(X[y-12+20:y+12+20,x:x+W],g); xs=np.where(g.max(0)>.1)[0]; right=max(right,x+xs[-1])
        if dot: X[y-7+20:y+7+20,31:45]=1; X[y-7:y+7,31:45]=0
    pal=T[0].pal(0); c=pal[pal[:,3]>0]; glow=c[c[:,:3].sum(1).argmin(),:3]/255.
    im=over(np.zeros(X.shape+(4,)),glow,np.clip(blur(grow(X,1),1.6)*1.1,0,1)); im=over(im,WHITE,X); im[:16]=0
    for k,t in enumerate(T): t.x[:]=quant(im[20+500*k-4:20+500*k+508],t.pal(0)); t.save()
    s=Sheet(d+'staff_0.spz.un')
    for i in range(1,9):
        for p in s.s.parts(i): s.s.setrect(p.pos,x1=-256+436,u1=436); s.bbox(i)
    s.save(); print('credits right edge',right)
if __name__=='__main__':
    os.makedirs(R+'/work/gfx/preview',exist_ok=True); menus(); names(); inplace(); psel_demo(); robots(); plates(); afterschool(); credits()
