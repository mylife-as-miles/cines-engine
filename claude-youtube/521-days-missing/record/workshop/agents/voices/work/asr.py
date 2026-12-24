"""python asr.py small.en|... FILE:FROM:TO ...  -> words of each piece (one model load)"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=3)
for a in sys.argv[1:]:
    f,t0,t1=a.split('@'); t0=float(t0); t1=float(t1)
    p=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(p,np.float32)
    x=x[int(t0*16000):int(t1*16000) if t1>0 else None]
    x=np.concatenate([np.zeros(4800,np.float32),x,np.zeros(8000,np.float32)])
    segs,_=m.transcribe(x,beam_size=5,language='en',vad_filter=False,word_timestamps=True,condition_on_previous_text=False)
    w=[(q.word.strip(),round(q.start-0.3+t0,2),round(q.end-0.3+t0,2),round(q.probability,2)) for s in segs for q in s.words]
    print(f'{f.split("/")[-1]} {t0}-{t1}:',' '.join(q[0] for q in w)); print('     ',w)
