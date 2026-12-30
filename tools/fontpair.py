"""Font preview next to the real game picture.   py -3.11 tools/fontpair.py -> work/ui/font_pair.png (top: game, bottom: preview made from work/font/font.fnt)
Needs work/ui/dialogue.png (opening line of Tale of Love stage 15)."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,font
from PIL import Image
U=font.R+'/work/ui/'; T='I named the very first machine I built after\nalmighty God and my beloved daughter.'
im=Image.open(U+'dialogue.png').convert('RGB'); k=1.167      # the picture shows 502 of the 512 columns
box=(96,372,524,424); game=im.crop(box)
def ink(p): m=np.asarray(p.convert('L'))>170; x=np.where(m.any(0))[0]; y=np.where(m.any(1))[0]; return x[0],y[0],x[-1],y[-1]
a=ink(game); g=font.Game(); best=None
p=g.draw(Image.new('RGB',(400,60),(70,60,140)),4,2,T); p=p.resize((round(400*k),round(60*im.height/448)),Image.BICUBIC); b=ink(p)
prev=Image.new('RGB',game.size,(70,60,140)); prev.paste(p,(int(a[0]-b[0]),int(a[1]-b[1])))
out=Image.new('RGB',(game.width,game.height*2+4),(255,255,0)); out.paste(game,(0,0)); out.paste(prev,(0,game.height+4))
out.resize((out.width*2,out.height*2),Image.LANCZOS).save(U+'font_pair.png'); print('ink size game',a[2]-a[0],a[3]-a[1],'preview',b[2]-b[0],b[3]-b[1])
