"""EE disassembler for SLPS_203.80.  py -3.11 tools/ee.py ADDR COUNT | py -3.11 tools/ee.py all  (writes work/source/dis.txt)"""
import struct,sys,re,capstone,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
B=open(os.path.join(R,'work/source/disc/SLPS_203.80'),'rb').read()[0x80:0x80+0x17cb80]; BASE=0x100000
MD=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS3|capstone.CS_MODE_32|capstone.CS_MODE_LITTLE_ENDIAN)
RN='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
def ee(w):
    op=w>>26;rs,rt,rd,sa=w>>21&31,w>>16&31,w>>11&31,w>>6&31;im=w&0xffff;r=RN
    if im>32767: im-=65536
    n={0x1e:'lq',0x1f:'sq',0x36:'lqc2',0x3e:'sqc2',0x1a:'ldl',0x1b:'ldr'}.get(op)
    if n: return f'{n} ${r[rt]}, {im:#x}(${r[rs]})'
    if op==0x19: return f'daddiu ${r[rt]}, ${r[rs]}, {im:#x}'
    if op==0x1c and w&63==0x28 and sa==0x10: return f'move.q ${r[rd]}, ${r[rs]}'
    if op==0:
        n={0x38:'dsll',0x3a:'dsrl',0x3b:'dsra',0x3c:'dsll32',0x3e:'dsrl32',0x3f:'dsra32'}.get(w&63)
        if n: return f'{n} ${r[rd]}, ${r[rt]}, {sa}'
        n={0x2c:'dadd',0x2d:'daddu',0x2f:'dsubu',0x14:'dsllv',0x16:'dsrlv',0x17:'dsrav'}.get(w&63)
        if n: return f'{n} ${r[rd]}, ${r[rs]}, ${r[rt]}'
        if w&63==0x18 and rd: return f'mult ${r[rd]}, ${r[rs]}, ${r[rt]}'
    return f'.word op{op:x} fn{w&63:x} sa{sa:x} ${r[rs]} ${r[rt]} ${r[rd]}'
def word(a): return struct.unpack_from('<I',B,a-BASE)[0]
def one(a):
    w=word(a); sp=w>>26 in(0x1c,0x1e,0x1f,0x19,0x1a,0x1b,0x36,0x3e) or(w>>26==0 and(w&63 in(0x14,0x16,0x17,0x2c,0x2d,0x2f,0x38,0x3a,0x3b,0x3c,0x3e,0x3f) or(w&63==0x18 and w>>11&31)))
    t=None if sp else next(MD.disasm(struct.pack('<I',w),a),None)
    return f'{a:08x} {w:08x} '+(f'{t.mnemonic} {t.op_str}' if t else ee(w))
def cstr(a): o=a-BASE; return B[o:B.index(b'\0',o)]
if __name__=='__main__':
    if sys.argv[1]=='all':
        open(os.path.join(R,'work/source/dis.txt'),'w').write('\n'.join(one(a) for a in range(BASE,BASE+0x17c000,4)))
    else:
        a=int(sys.argv[1],16)
        for i in range(int(sys.argv[2],0)): print(one(a+4*i))
