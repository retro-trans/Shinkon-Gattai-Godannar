"""LZS encoder (see tools/lzs.c). enc(orig_member, new_data) keeps the member's header and name; best window/length split is chosen."""
import ctypes,os,struct
_P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'lzs')
if not os.path.exists(_P+'.dll'): __import__('subprocess').run(['gcc','-O2','-shared','-o',_P+'.dll',_P+'.c'],check=True)      # first use in a fresh clone
_L=ctypes.CDLL(_P+'.dll').lzs
def stream(d,lb):
    cap=len(d)*9//8+64; b=ctypes.create_string_buffer(cap); n=_L(d,len(d),lb,b,cap); assert n>=0; return b.raw[:n]
_c={}
def enc(m,d,lbs=(3,4,5,6,7)):
    k=(hash(m),hash(d))
    if k not in _c: _c[k]=_enc(m,d,lbs)
    return _c[k]
def _enc(m,d,lbs):
    q=m.index(b'\0',0x20); B=0x20+(q+1-0x20+3)//4*4; lb0=struct.unpack_from('<H',m,B+10)[0]
    lb,s=min(((lb,stream(d,lb)) for lb in (lbs or (lb0,))),key=lambda x:len(x[1]))
    h=bytearray(m[:B+24]); struct.pack_into('<I',h,B+4,len(d)); struct.pack_into('<H',h,B+10,lb); struct.pack_into('<I',h,B+12,B+24+len(s))
    return bytes(h)+s
