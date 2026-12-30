"""Make the patch and prove that it works.   py -3.11 tools/package.py [VERSION]   -> work/output/Godannar_EN_v<VERSION>.xdelta
Needs xdelta3: tools/xdelta3.exe, the PATH, or its location in XDELTA3_EXE."""
import os,sys,shutil,subprocess,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build,extract
X=os.environ.get('XDELTA3_EXE') or next((p for p in(os.path.join(os.path.dirname(os.path.abspath(__file__)),'xdelta3.exe'),shutil.which('xdelta3')) if p and os.path.exists(p)),None)
def sha(p):
    h=hashlib.sha1()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<22),b''): h.update(b)
    return h.hexdigest()
def main():
    if not X: sys.exit('xdelta3 not found')
    b=build.R+'/work/output/Godannar_EN_v%s'%(sys.argv[1] if len(sys.argv)>1 else build.VER); t=b+'.check'
    subprocess.run([X,'-e','-9','-S','djw','-B','268435456','-f','-s',extract.ORIG,b+'.bin',b+'.xdelta'],check=True)
    try:
        subprocess.run([X,'-d','-f','-s',extract.ORIG,b+'.xdelta',t],check=True); x,y=sha(b+'.bin'),sha(t)
    finally:
        if os.path.exists(t): os.remove(t)
    print(os.path.basename(b)+'.xdelta',os.path.getsize(b+'.xdelta'),'bytes; patched disc',y,'OK' if x==y else 'DIFFERENT'); sys.exit(x!=y)
if __name__=='__main__': main()
