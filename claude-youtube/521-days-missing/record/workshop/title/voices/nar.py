import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
R='/home/user/cines-engine/claude-youtube/521-days-missing/'
T={l['id']:l for l in json.load(open(R+'audio/vo/timing_v2.json'))}
M=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2); out={}
for k in sys.argv[2:]:
    w=wave.open(R+'audio/vo/scratch/v2/'+k.replace('.','_')+'.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    n=int(len(x)/sr*16000); y=np.interp(np.arange(n)/16000,np.arange(len(x))/sr,x).astype(np.float32); pad=np.zeros(8000,np.float32)
    s,_=M.transcribe(np.concatenate([pad,y,pad]),beam_size=5,language="en",vad_filter=False,condition_on_previous_text=False,word_timestamps=True,initial_prompt=T[k]["text"])
    W=[[q.word.strip(),round(q.start-.5,2),round(q.end-.5,2)] for g in s for q in g.words]; out[k]=W
    print(k,round(len(x)/sr,3)," ".join(f"{a}@{b:.2f}" for a,b,c in W),flush=True)
json.dump(out,open(sys.argv[1],"w"))
