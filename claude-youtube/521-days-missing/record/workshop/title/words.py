"""words.py: when each word of the six real recordings is heard (seconds in the recording) -> words.json"""
import json, sys, wave, numpy as np
from faster_whisper import WhisperModel
R='/home/user/cines-engine/claude-youtube/521-days-missing/'
T={l['id']:l for l in json.load(open(R+'audio/vo/timing_v2.json')) if l['id'].endswith('r')}
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=3); out={}
for k,l in T.items():
    w=wave.open(R+'audio/vo/scratch/v2/'+k.replace('.','_')+'.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if w.getnchannels()>1: x=x.reshape(-1,w.getnchannels()).mean(1)
    n=int(len(x)/sr*16000); y=np.interp(np.arange(n)/16000,np.arange(len(x))/sr,x).astype(np.float32); pad=np.zeros(8000,np.float32)
    s,_=m.transcribe(np.concatenate([pad,y,pad]),beam_size=5,language='en',vad_filter=False,condition_on_previous_text=False,word_timestamps=True,initial_prompt=l['text'])
    W=[[q.word.strip(),round(q.start-.5,3),round(q.end-.5,3),round(q.probability,2)] for g in s for q in g.words]
    out[k]={'dur':len(x)/sr,'text':l['text'],'words':W}; print(k,round(len(x)/sr,2),len(l['text'].split()),len(W)); print(' '.join(f"{a}@{b:.2f}" for a,b,c,p in W),flush=True)
json.dump(out,open(sys.argv[1],'w'),indent=1)
