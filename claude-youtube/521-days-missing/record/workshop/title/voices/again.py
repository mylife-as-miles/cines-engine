import sys, wave, numpy as np
from faster_whisper import WhisperModel
M=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2)
for f in sys.argv[1:]:
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; sr=w.getframerate()
    n=int(len(x)/sr*16000); y=np.interp(np.arange(n)/16000,np.arange(len(x))/sr,x).astype(np.float32); pad=np.zeros(8000,np.float32)
    s,_=M.transcribe(np.concatenate([pad,y,pad]),beam_size=5,language="en",vad_filter=False,condition_on_previous_text=False)
    print(f.split("/")[-1],round(len(x)/sr,3),"s peak",round(20*np.log10(np.abs(x).max()),1),"|"," ".join(q.text.strip() for q in s))
