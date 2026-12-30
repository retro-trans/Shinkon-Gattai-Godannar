"""review.py FILE [FROM TO] : source and translation side by side (local use, prints Japanese)"""
import sys,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding='utf8')
import text,ftx,charset,json
f=sys.argv[1]; a,b=(int(x) for x in (sys.argv[2:4] or (0,99999)))
E=text.read(f); N='- Goh Anna Shizuru Kouji Ekat Kukra Shadow Luna Mouk Shuku Knight Ellis Lou Ken Mira Kiriko Kage Tatsuya Max Sakura Kei Hina Priest Konami Momo Ikeya Tsuchi Shimizu'.split()
J=json.load(open(text.R+'/work/source/script/%s.json'%f,encoding='utf8')) if os.path.exists(text.R+'/work/source/script/%s.json'%f) else None
for i in sorted(E):
    if a<=i<=b:
        j=J['%s.%04d'%(f,i)].replace('\n','/'); m=re.match(r'\{fc(..)\}',j); n=int(m[1],16) if m else 0
        print(i,(N[n] if n<len(N) else m[1])+':' if m else '',j[6:] if m else j,'=',E[i])
