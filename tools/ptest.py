"""Playtest session with its own memory card.   py -3.11 tools/ptest.py RUN NAME [-l STATE] [-i IMAGE] [-t SECONDS] CMD...
Pictures: RUN/tmp/NAME/nnn.png (full size, only when the screen changed) and sheets of 42 RUN/tmp/NAME.pN.png. RUN/cards/NAME is the card folder (copy one there first to continue).
CMD: everything emu.py knows (N, N:btn, save=, poke=), and
 talk=N       watch up to N frames, a picture every 50 frames, stop when a battle starts (lock-on flag)
 watch=N      the same without stopping
 mash=N       press START every 40 frames for N frames (skips scenes)
 win=SLOTS    cheat: own health full, enemies (health slots, e.g. 1 or 13) at 1; random attacks until they are down
 lose=N       no cheat, no input, until the own health is 0 or N frames have passed"""
import sys,os,struct,time,random,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from emu import Session
from PIL import ImageChops
from pathlib import Path
A=[0x2a9264+0x90*i for i in range(4)]
def main():
    p=argparse.ArgumentParser(); p.add_argument('run'); p.add_argument('name'); p.add_argument('-l'); p.add_argument('-i',default=str(emu.CUR)); p.add_argument('-t',type=float,default=52); p.add_argument('--seed',type=int,default=1); p.add_argument('cmds',nargs='*'); a=p.parse_intermixed_args()
    run=Path(a.run); out=run/'tmp'/a.name; out.mkdir(parents=True,exist_ok=True); [f.unlink() for f in out.glob('*.png')]; card=run/'cards'/a.name; card.mkdir(parents=True,exist_ok=True)
    T=time.time(); shots=[]; last=[None]; fr=[0]; R=random.Random(a.seed)
    left=lambda: a.t-(time.time()-T)
    def snap(im,tag):
        if im is None: return
        s=im.convert('L').resize((96,72))
        if last[0] is not None and sum(ImageChops.difference(s,last[0]).histogram()[14:])<90: return
        last[0]=s; im.save(out/f'{len(shots):03d}.png'); shots.append((f'{tag} @{fr[0]}',im))
    def step(g,n,b=()): fr[0]+=n; return emu.step(g,n,b)
    with Session(emu.BIOS,a.i,storage=str(card)) as g:
        if a.l: g.load_state(run/'states'/(a.l+'.p2s') if (run/'states'/(a.l+'.p2s')).exists() else emu.statepath(a.l))
        hp=lambda i:struct.unpack('<f',g.read_memory(A[i],4))[0]; w=lambda i,v:g.write_memory(A[i],struct.pack('<f',v)); fight=lambda:g.read_memory(0x2abeac,1)[0]==1
        try:
            for c in a.cmds:
                if left()<0: print('time up before',c); break
                k,_,v=c.partition('=')
                if k in('talk','watch'):
                    n=0
                    while n<int(v) and left()>0:
                        snap(step(g,50),k); n+=50
                        if k=='talk' and fight(): print('battle at',fr[0]); break
                elif k=='mash':
                    n=0
                    while n<int(v) and left()>0 and not fight(): step(g,5,['start']); im=step(g,35); n+=40; (n%200==0) and snap(im,k)
                elif k=='win':
                    E=[int(x) for x in v]; n=0
                    while left()>0:
                        for i in range(4):
                            if i in E:
                                if hp(i)>5: w(i,1)
                            elif hp(i)>0: w(i,1000)
                        if all(hp(i)<=0 for i in E): print('won at',fr[0]); break
                        d=R.choice(['right','up','down','right','left']); b=R.choice(['square','triangle','circle','cross','l1','r1','l2','r2'])
                        if R.random()<.35: step(g,R.choice([20,40,60]),[d])
                        for _ in range(R.choice([1,3])): step(g,6,[d,b] if R.random()<.5 else [b]); im=step(g,8)
                        n+=1
                        if n%12==0: snap(im,k)
                    else: print('not won',[hp(i) for i in range(4)])
                elif k=='lose':
                    n=0
                    while n<int(v) and left()>0:
                        snap(step(g,100),k); n+=100
                        if hp(0)<=0: print('lost at',fr[0]); break
                elif k=='hp': print('hp',[hp(i) for i in range(4)],'flag',fight())
                elif k=='save': g.save_state(run/'states'/(v+'.p2s'))
                elif k=='poke':
                    for q in v.split(','): x,y,z=q.split(':'); g.write_memory(int(x,16),(int(y,0)&(1<<8*int(z))-1).to_bytes(int(z),'little'))
                elif ':' in c:
                    rep=1
                    if '*' in c: r,c=c.split('*'); rep=int(r)
                    n,b=c.split(':')
                    for _ in range(rep): step(g,int(n),b.split('+')); im=step(g,12)
                    snap(im,c)
                else: snap(step(g,int(c)),'')
        finally:
            for f in (run/'tmp').glob(a.name+'.p*.png'): f.unlink()
            for i in range(0,len(shots),42): emu.sheet(shots[i:i+42],run/'tmp'/(f'{a.name}.p{i//42+1}.png'),6,.5)
    print(a.name,len(shots),'pictures',f'{time.time()-T:.0f}s')
if __name__=='__main__': main()
