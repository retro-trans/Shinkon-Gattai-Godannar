"""Movie subtitles: drawn with the game's own font into each decoded frame just before it is displayed.
Hooks (SLPS_203.80): 0x1AA55C  jal mwPlyStartAfs   -> remember which movie starts (a2 = index in SFD.AFS)
                     0x1AA7B0  jal copy(dst,frame) -> copy, then draw the cue for this frame number
                     0x1A3924  jal in the text drawing routine -> forget that the font's palette is in video memory, so it is sent again
                               (bug of the original game: a battle that follows a movie, Tale of Love stage 4, ends with empty text boxes)
The routine sits in the executable's empty second segment (0x2B8C00, heap start moved up by 1 KB);
the cue table is stored in unused glyph slots of font.fnt, which stays in memory (pointer at 0x2A3BC0)."""
import os,sys,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import font
R=font.R; CUES=R+'/work/translation/en/subtitles/movies.txt'; NAMES=['op','rb00','rb01','rb02']; FPS=[24.,24000/1001,24000/1001,24000/1001]
BASE=0x2b8c00; ROOM=0x400; FONTP=0x2a3bc0; PLAYER=0x27cbfc; PALETTE=0x28a888; SLOT0=900; OFF=font.G0+304*SLOT0; H=368; LINE=22; BOTTOM=358
def cues():
    r=[]
    for l in open(CUES,encoding='utf8'):
        if l.strip() and l[0]!='#': m,a,b,t=l.rstrip('\n').split(' ',3); r.append((NAMES.index(m),float(a),float(b),t.split('|')))
    last={}
    for m,a,b,t in r: assert last.get(m,0)<=a<b,(m,a); last[m]=b
    return r
def table():
    """record: u16 movie, u16 bytes to next record, u16 first frame, u16 end frame, (u16 glyph, x, y)..., 0xFFFF ; table ends with movie 0xFFFF"""
    g=font.Game(); out=b''; n=0
    for m,a,b,t in cues():
        q=b''
        for i,l in enumerate(t):
            w=g.width(l); assert w<=470,(w,l); x=(512-w)//2; y=BOTTOM-LINE*(len(t)-i)
            for c in l:
                if c!=' ': q+=struct.pack('<3H',font.SLOT[c],x,y)
                x+=g.width(c)
        q+=b'\xff\xff'; out+=struct.pack('<4H',m,8+len(q),round(a*FPS[m]),round(b*FPS[m]))+q; n+=1
    return out+b'\xff'*8,n
def patchfont(d):
    t,_=table(); assert max(font.SLOT.values())<SLOT0 and OFF+len(t)<=len(d); d=bytearray(d); d[OFF:OFF+len(t)]=t; return bytes(d)
REG={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def asm(src,base):
    """small MIPS assembler (only what is needed here)"""
    L=[]; lab={}
    for l in src.split('\n'):
        l=l.split('#')[0].strip()
        while ':' in l: a,l=l.split(':',1); lab[a.strip()]=base+4*len(L); l=l.strip()
        if l: L.append(l)
    I={'addiu':9,'andi':12,'ori':13,'lui':15,'lw':35,'lhu':37,'lbu':36,'sw':43,'slti':10,'sltiu':11}; F={'addu':33,'subu':35,'or':37,'and':36,'sltu':43,'slt':42}; SH={'sll':0,'srl':2,'sra':3}; out=[]
    num=lambda s:lab[s] if s in lab else int(s,0)
    for k,l in enumerate(L):
        op,_,a=l.partition(' '); a=[x.strip() for x in a.split(',')] if a else []; pc=base+4*k
        if op=='nop': w=0
        elif op in F: w=REG[a[1]]<<21|REG[a[2]]<<16|REG[a[0]]<<11|F[op]
        elif op in SH: w=REG[a[1]]<<16|REG[a[0]]<<11|num(a[2])<<6|SH[op]
        elif op=='lui': w=15<<26|REG[a[0]]<<16|num(a[1])&0xffff
        elif op in('lw','lhu','lbu','sw'): o,r=a[1][:-1].split('('); w=I[op]<<26|REG[r]<<21|REG[a[0]]<<16|num(o)&0xffff
        elif op in I: w=I[op]<<26|REG[a[1]]<<21|REG[a[0]]<<16|num(a[2])&0xffff
        elif op in('beq','bne'): w=(4 if op=='beq' else 5)<<26|REG[a[0]]<<21|REG[a[1]]<<16|((num(a[2])-pc-4)>>2)&0xffff
        elif op in('j','jal'): w=(2 if op=='j' else 3)<<26|num(a[0])>>2&0x3ffffff
        elif op=='jr': w=REG[a[0]]<<21|8
        else: raise ValueError(l)
        out.append(w)
    return struct.pack('<%dI'%len(out),*out),lab
hi=lambda a:(a+0x8000)>>16; lo=lambda a:a&0xffff
def code():
    cur=BASE+ROOM-16
    src=f'''
start:  lui t0,{hi(cur)}
        j 0x17b1b8
        sw a2,{lo(cur)}(t0)
text:   lui t0,{hi(PALETTE)}
        j 0x156350
        sw zero,{lo(PALETTE)}(t0)
frame:  addiu sp,sp,-32
        sw ra,0(sp)
        sw a0,16(sp)
        jal 0x155220
        nop
        lw ra,0(sp)
        lw a0,16(sp)
        addiu sp,sp,32
        lui t0,{hi(PLAYER)}
        lw t0,{lo(PLAYER)}(t0)
        lw t1,0x74(t0)            # frame number
        lui t0,{hi(cur)}
        lw t2,{lo(cur)}(t0)       # movie
        lui t0,{hi(FONTP)}
        lw a1,{lo(FONTP)}(t0)     # font
        beq a1,zero,out
        lui t3,{OFF>>16}
        ori t3,t3,{OFF&0xffff}
        addu a2,a1,t3
find:   lhu t3,0(a2)
        ori t4,zero,0xffff
        beq t3,t4,out
        lhu t5,2(a2)
        bne t3,t2,next
        lhu t6,4(a2)
        slt t7,t1,t6
        bne t7,zero,next
        lhu t6,6(a2)
        slt t7,t1,t6
        bne t7,zero,draw
        nop
next:   j find
        addu a2,a2,t5
draw:   addiu a2,a2,8
glyph:  lhu t0,0(a2)
        ori t4,zero,0xffff
        beq t0,t4,out
        lhu t1,2(a2)              # x
        lhu t2,4(a2)              # y
        addiu a2,a2,6
        sll t3,t0,8               # glyph * 304
        sll t4,t0,5
        addu t3,t3,t4
        sll t4,t0,4
        addu t3,t3,t4
        addu t3,t3,a1
        addiu t3,t3,{font.G0+16}
        ori t9,zero,24            # rows left
row:    addiu t0,zero,0           # column
pix:    srl t4,t0,1
        addu t4,t4,t3
        lbu t4,0(t4)
        andi t5,t0,1
        beq t5,zero,low
        nop
        srl t4,t4,4
low:    andi t4,t4,15
        beq t4,zero,skip
        addu t5,t1,t0             # X
        srl t6,t5,4               # column block * 16*368*4 = 0x5c00
        sll t7,t6,14
        sll t8,t6,13
        addu t7,t7,t8
        sll t8,t6,10
        subu t7,t7,t8
        andi t5,t5,15
        sll t5,t5,2
        addu t7,t7,t5
        sll t5,t2,6
        addu t7,t7,t5
        addu t7,t7,a0
        slti t5,t4,8
        beq t5,zero,light
        slti t5,t4,4
        beq t5,zero,put
        lui t6,0x8000             # solid outline
        lw t6,0(t7)               # soft outline: half brightness
        srl t6,t6,1
        lui t5,0x7f
        ori t5,t5,0x7f7f
        and t6,t6,t5
        lui t5,0x8000
        beq zero,zero,put
        or t6,t6,t5
light:  addiu t4,t4,-7            # 1..8 -> 0x1f..0xf8
        sll t5,t4,5
        subu t5,t5,t4
        sll t6,t5,8
        or t6,t6,t5
        sll t5,t5,16
        or t6,t6,t5
        lui t5,0x8000
        or t6,t6,t5
put:    sw t6,0(t7)
skip:   addiu t0,t0,1
        slti t4,t0,24
        bne t4,zero,pix
        nop
        addiu t3,t3,12
        addiu t9,t9,-1
        bne t9,zero,row
        addiu t2,t2,1
        j glyph
        nop
out:    jr ra
        nop
'''
    c,lab=asm(src,BASE); assert len(c)<=ROOM-16,len(c); return c,lab
def patchelf(e):
    """returns the patched executable (same number of sectors)"""
    e=bytearray(e); c,lab=code(); seg=0x17cc00; assert struct.unpack_from('<4I',e,0x54)==(1,seg,BASE,BASE)
    e[seg:]=c.ljust(ROOM,b'\0'); assert len(e)<=762*2048
    struct.pack_into('<II',e,0x54+16,ROOM,ROOM); struct.pack_into('<I',e,0x54+24,7); struct.pack_into('<I',e,0x20,0); struct.pack_into('<HHH',e,0x2e,0,0,0)     # loadable code segment, section headers dropped
    at=lambda va:va-0x100000+0x80
    def word(va,old,new): assert struct.unpack_from('<I',e,at(va))[0]==old,hex(va); struct.pack_into('<I',e,at(va),new)
    word(0x1001d8,0x24848c00,0x24848c00+ROOM); word(0x1aa55c,0x0c000000|0x17b1b8>>2,0x0c000000|lab['start']>>2); word(0x1a3924,0x0c000000|0x156350>>2,0x0c000000|lab['text']>>2); word(0x1aa7b0,0x0c000000|0x155220>>2,0x0c000000|lab['frame']>>2)
    return bytes(e)
if __name__=='__main__': t,n=table(); print(n,'cues,',len(t),'bytes in the font,',len(code()[0]),'bytes of code')
