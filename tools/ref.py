"""ref.py ADDR... : code that loads an address (lui+addiu / $gp / lui+load), functions that call ADDR, and data words equal to it"""
import struct,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); r=open(R+'/work/source/disc/SLPS_203.80','rb').read()[0x80:0x80+0x17cb80]; B=0x100000; GP=0x2847f0
w=struct.unpack('<%dI'%(len(r)//4),r); END=(0x224000-B)//4
def fn(i):
    while i>0 and not(w[i]>>16==0x27bd and w[i]&0x8000): i-=1
    return B+4*i
for a in sys.argv[1:]:
    a=int(a,16); out=[]
    for i in range(END):
        x=w[i]; op=x>>26
        if op==3 and (x&0x3ffffff)<<2==a: out.append(('call',i))
        if op in(8,9) or op>=32:
            s=x>>21&31; o=x&0xffff; o-=(o&0x8000)*2
            if s==28 and (GP+o)==a: out.append(('gp %s'%({9:'lea'}.get(op) or ('store' if op in(40,41,43,57,63) else 'load')),i))
            elif s!=28:
                for j in range(i-1,max(i-14,0),-1):
                    y=w[j]
                    if y>>26==15 and (y>>16&31)==s:
                        if ((y&0xffff)<<16)+o==a: out.append(('lea' if op==9 else 'store' if op in(40,41,43,57,63) else 'load',i))
                        break
    print(hex(a),[('%s %x in %x'%(k,B+4*i,fn(i))) for k,i in out],'data',[hex(B+4*i) for i in range(END,len(w)) if w[i]==a])
