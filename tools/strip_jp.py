"""The translation is edited as .txt (ignored by git) and committed as .en.json, English only.
 py -3.11 tools/strip_jp.py          write the .en.json copies; refuses anything that still contains Japanese. Run before every commit.
 py -3.11 tools/strip_jp.py unpack   write the .txt files from the .en.json copies (fresh clone); keeps .txt files that differ unless --force is given"""
import os,sys,re,json
EN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work/translation/en')
JP=re.compile('[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]')
REC='system sample vs minivs story00 story01 story02'.split(); LINES=['graphics/credits','subtitles/movies']      # records with IDs; plain lists of lines
def pack():
    bad=0
    for f in REC+LINES:
        L=open(EN+'/%s.txt'%f,encoding='utf8').read().split('\n'); k=[i+1 for i,l in enumerate(L) if JP.search(l)]
        if k: print(f,'Japanese text left in lines',k[:9]); bad+=1; continue
        d=L if f in LINES else {'%s.%s'%(f,l[:4]):l[5:] for l in L if l}
        json.dump(d,open(EN+'/%s.en.json'%f,'w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=1); print(f,len(d),'lines' if f in LINES else 'records')
    return bad
def unpack(force):
    bad=0
    for f in REC+LINES:
        d=json.load(open(EN+'/%s.en.json'%f,encoding='utf8')); t='\n'.join(d) if f in LINES else ''.join('%s %s\n'%(k[-4:],v) for k,v in d.items()); p=EN+'/%s.txt'%f
        if os.path.exists(p) and not force and open(p,encoding='utf8').read()!=t: print('kept, differs from the .en.json copy:',f+'.txt'); bad+=1; continue
        open(p,'w',encoding='utf8',newline='\n').write(t); print(f+'.txt')
    return bad
if __name__=='__main__': sys.exit(unpack('--force' in sys.argv) if 'unpack' in sys.argv else pack())
