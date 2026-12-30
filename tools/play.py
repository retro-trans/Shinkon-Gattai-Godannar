"""Play a story stage by itself (testing only): win every fight, let all dialogue run, save contact sheets.
py -3.11 tools/play.py ROUTE STAGE [LEVEL] [-t SECONDS]    ROUTE 1 = Tale of Love, 2 = Tale of Sorrow; STAGE 1.. in list order
Starts from state n3 (main menu, everything unlocked). Pictures: work/emu/play/R_SS_nn.png, one every 80 frames, only when the screen changed; dialogue frames are what we want."""
import sys,struct,time,argparse
sys.path.insert(0,__import__('os').path.dirname(__file__))
import emu
from emu import Session
from PIL import Image,ImageChops
HP=[0x2a9264+0x90*i for i in range(4)]
def main():
    p=argparse.ArgumentParser(); p.add_argument('route',type=int); p.add_argument('stage',type=int); p.add_argument('level',nargs='?',type=int,default=0)
    p.add_argument('-t',type=float,default=50); p.add_argument('--state',default='n3'); p.add_argument('--go',action='store_true',help='state is already inside a stage'); p.add_argument('--after',type=int,default=3500); p.add_argument('--save'); a=p.parse_args()
    out=emu.EMU/'play'; out.mkdir(exist_ok=True); shots=[]; T=time.time(); last=None; fr=0
    with Session(emu.BIOS,str(emu.CUR)) as g:
        g.load_state(emu.statepath(a.state)); P=lambda s:emu.press(g,s); hp=lambda:[struct.unpack('<f',g.read_memory(x,4))[0] for x in HP]
        if not a.go:
            for _ in range(a.route-1): P('5:down'); emu.step(g,30)
            P('5:start'); emu.step(g,180); P('5:start'); emu.step(g,180)
            for _ in range(a.stage-1): P('5:down'); emu.step(g,20)
            shots.append((0,emu.step(g,40))); P('5:start')
        n=idle=won=0; mv=['right','left']
        while time.time()-T<a.t:
            h=hp(); n+=1; fight=g.read_memory(0x2abeac,1)[0]==1 or (h[1]>0 and min(h)<999)        # lock-on active, or somebody already hurt
            if fight:
                won=fr
                for i in(0,2):
                    if 0<h[i]<900: g.write_memory(HP[i],struct.pack('<f',1000))
                for i in(1,3):
                    if 5<h[i]<=1000: g.write_memory(HP[i],struct.pack('<f',5))
                for s in('24:'+mv[n//6%2],'5:square','5:square','5:triangle'): P(s)
                fr+=79; im=emu.step(g,1)
                if n%5: continue
            else:
                im=emu.step(g,110); fr+=110; idle+=1
                if idle%14==0: P('4:cross')                     # picks a machine when asked
                if won and fr-won>a.after: break
            s=im.convert('L').resize((64,48))
            if last is None or sum(ImageChops.difference(s,last).histogram()[12:])>120: shots.append((fr,im.copy())); last=s
        print('hp',[round(x) for x in hp()])
        if a.save: g.save_state(emu.statepath(a.save))
    for k in range(0,len(shots),42): emu.sheet([(str(f),im) for f,im in shots[k:k+42]],out/('%d_%02d_%d.png'%(a.route,a.stage,k//42)),6,.4)
    print(a.route,a.stage,len(shots),'shots',fr,'frames')
if __name__=='__main__': main()
