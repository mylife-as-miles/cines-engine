import sys,json,wave,numpy as np,time
from faster_whisper import WhisperModel
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2)
for i in range(12):
    wv=wave.open(f"b{i}.wav"); X=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768; t=time.time()
    s,_=m.transcribe(X,word_timestamps=True,beam_size=1,language="en",condition_on_previous_text=False); W=[[w.word.strip(),round(i*25+w.start,2),round(i*25+w.end,2)] for x in s for w in x.words]
    json.dump(W,open(f"w{i}.json","w")); print(i,round(time.time()-t),"s"," ".join(w[0] for w in W),flush=True)
