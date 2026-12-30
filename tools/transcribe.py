"""Transcribe audio on the CPU:  py -3.11 tools/transcribe.py MODEL OUT.json FILE..."""
import sys,json,os
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding='utf8')
m=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=6); out={}
for f in sys.argv[3:]:
    s,_=m.transcribe(f,language='ja',beam_size=5,word_timestamps=True,condition_on_previous_text=False,initial_prompt=os.environ.get('PROMPT') or None)
    out[os.path.basename(f)]=r=[(round(x.start,2),round(x.end,2),round(x.avg_logprob,2),x.text) for x in s]
    print(f); [print('  ',*x) for x in r]
json.dump(out,open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False,indent=0)
