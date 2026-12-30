"""UI element map.   py -3.11 tools/uimap.py -> work/ui/ui.json, work/ui/labelled_*.png
sprites: every part of the sprite files changed by the patch: sprite id, part, texture rectangle (u,v,w,h) and place relative to the sprite origin (x,y,w,h).
screens: elements of the main screens, in pixels of the picture next to it (586x440, the visible part of the 512x448 frame)."""
import os,sys,glob,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import spr,sprview
from PIL import Image,ImageDraw
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); U=R+'/work/ui/'
TEXT={'story box':{'x':88,'y':376,'w':402,'lines':2,'line_height':23,'spacing':-4},'battle box':{'w':402,'lines':3},'system window':{'lines':5},'movie subtitle':{'w':470,'line_height':22,'bottom':358,'frame':[512,368]}}
SCREENS={'main_menu':[('title','MAIN MENU',0,8,366,34)]+[('mode_'+i,t,x,y,110,104) for i,t,x,y in (('love','Tale of Love',276,42),('after_school','After-School Battle',372,99),('versus','Versus',464,42),('sorrow','Tale of Sorrow',276,157),('survival','Survival',372,214),('coop','Co-op Versus',464,157),('options','Options',276,271),('ranking','Ranking',372,320),('save','Save / Load',464,271))]+[('help','help line',0,385,586,38)],
 'stage_list':[('route','Tale of Love',15,45,110,100),('selected','selected stage',248,222,338,28)]+[('row_%d'%i,'stage title',320,114+36*k,266,30) for i,k in ((1,0),(2,1),(3,2),(5,4),(6,5),(7,6))],
 'options':[('title','Options',48,18,110,100)]+[('row_%d'%i,t,0,130+36*i,196,30) for i,t in enumerate('Sound,BGM Volume,SFX Volume,Voice Volume,Screen Position,Controls,3D Cut-Ins,Pilot Helmets'.split(','))],
 'dialogue':[('portrait','portrait',10,344,68,84),('name','speaker name',84,346,128,24),('text','story box',86,372,484,56)]}
def main():
    src={os.path.basename(p).replace('.un',''):p for p in glob.glob(R+'/work/source/pac/**/*.spz.un',recursive=True)}; out={}
    for p in sorted(glob.glob(R+'/work/gfx/out/*.spz')):
        n=os.path.basename(p); a=spr.Spr(open(src[n],'rb').read()); A=sprview.assign(a,os.path.dirname(src[n])); s=spr.Spr(open(p,'rb').read()); E=[]
        for i in range(s.n):
            t=A.get(i) or {}
            for k,q in enumerate(s.parts(i)):
                x=t.get(k) if isinstance(t,dict) else (t[k] if k<len(t) else None)
                E.append(dict(sprite=i,part=k,texture=str(x) if x is not None else None,uv=[q.u0,q.v0,q.u1-q.u0,q.v1-q.v0],at=[q.x0,q.y0,q.x1-q.x0,q.y1-q.y0]))
        out[n]=dict(textures=s.tex,parts=E)
    json.dump(dict(text_boxes=TEXT,screens={k:[dict(zip(('id','text','x','y','w','h'),e)) for e in v] for k,v in SCREENS.items()},sprites=out),open(U+'ui.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(out),'sprite files,',sum(len(v['parts']) for v in out.values()),'parts')
    for k,v in SCREENS.items():
        if not os.path.exists(U+k+'.png'): print('missing',k); continue
        im=Image.open(U+k+'.png').convert('RGB').resize((1172,880),Image.LANCZOS); d=ImageDraw.Draw(im)
        for i,t,x,y,w,h in v: d.rectangle((2*x,2*y,2*(x+w)-1,2*(y+h)-1),outline=(0,255,0),width=2); d.text((2*x+4,2*y+3),i,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0))
        im.save(U+'labelled_'+k+'.png')
if __name__=='__main__': main()
