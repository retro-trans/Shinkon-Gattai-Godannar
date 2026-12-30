"""Extract everything the other tools need from the Japanese disc.   py -3.11 tools/extract.py   -> work/source
Put "Shinkon Gattai Godannar!! (Japan).bin" in the project folder first. The disc image is only read."""
import os,sys,glob,hashlib,shutil,subprocess
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import pac
from psxdisc import Disc
ORIG=os.path.join(pac.R,'Shinkon Gattai Godannar!! (Japan).bin'); SHA='991d80ddea9e414d16b582485d825ee33cfcfcd0'
def main():
    if not os.path.exists(ORIG): sys.exit('Put the Japanese disc here first: '+os.path.normpath(ORIG))
    h=hashlib.sha1()
    with open(ORIG,'rb') as f:
        for b in iter(lambda:f.read(1<<22),b''): h.update(b)
    if h.hexdigest()!=SHA: sys.exit('This is not the supported disc (SLPS-20380): SHA-1 %s, expected %s'%(h.hexdigest(),SHA))
    D=pac.SRC+'/disc'; os.makedirs(D,exist_ok=True); d=Disc(ORIG)
    for e in d.walk():
        with open(D+'/'+e['name'],'wb') as f: f.write(d.read(e['lba'],e['size']))
        print(e['name'],e['size'])
    subprocess.run([sys.executable,H+'/pac.py','dump'],check=True)
    T=pac.SRC+'/text'; os.makedirs(T,exist_ok=True); V=pac.SRC+'/pac/BOOT.PAC/system.pac/vs_demo.pac/'
    for f,p in dict(font=V+'font.fnz.un',system=V+'system.ftz.un',vs=V+'vs.ftz.un',minivs=V+'minivs.ftz.un',sample=pac.SRC+'/pac/d_sample00.pac/sample.ftz.un',story00=pac.SRC+'/pac/st00_mini.pac/demo_st00.pac/story00.ftz.un',
                    story01=pac.SRC+'/pac/d_hed.pac/story01.ftz.un',story02=pac.SRC+'/pac/d_hed.pac/story02.ftz.un').items(): shutil.copyfile(p,T+'/'+f+('.fnt' if f=='font' else '.ftx'))
    subprocess.run([sys.executable,H+'/ftx.py'],check=True)
if __name__=='__main__': main()
