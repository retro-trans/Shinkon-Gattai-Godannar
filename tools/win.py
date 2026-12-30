"""Win a battle with random attacks (testing only).   py -3.11 tools/win.py NAME SEED ENEMIES    loads state eNAME, saves wNAME after the win; ENEMIES = health slots, 1 or 13 or 123"""
import os,sys,struct,random,time; sys.path.insert(0,__import__('os').path.dirname(os.path.abspath(__file__))); import emu
from emu import Session
r,seed,E=sys.argv[1],int(sys.argv[2]),[int(c) for c in sys.argv[3]]; R=random.Random(seed); T=time.time()
A=[0x2a9264+0x90*i for i in range(4)]
with Session(emu.BIOS,str(emu.CUR)) as g:
    g.load_state(emu.statepath('e'+r)); hp=lambda i:struct.unpack('<f',g.read_memory(A[i],4))[0]; w=lambda i,v:g.write_memory(A[i],struct.pack('<f',v))
    print('start',[hp(i) for i in range(4)])
    while time.time()-T<45:
        for i in range(4):
            if i in E: 
                if hp(i)>5: w(i,1)
            elif hp(i)>0: w(i,1000)
        if all(hp(i)<=0 for i in E): g.save_state(emu.statepath('w'+r)); print('WIN',r,seed,round(time.time()-T)); break
        d=R.choice(['right','up','down','right','left']); b=R.choice(['square','triangle','circle','cross','l1','r1','l2','r2'])
        if R.random()<.35: g.step(R.choice([20,40,60]),[d])
        for _ in range(R.choice([1,3])): g.step(6,[d,b] if R.random()<.5 else [b]); g.step(8,[])
    else: print('no',r,seed,[hp(i) for i in range(4)])
