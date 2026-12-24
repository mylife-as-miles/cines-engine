import sys,json
from faster_whisper import WhisperModel
import wave,numpy as np
wv=wave.open(sys.argv[1]); X=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2); off=float(sys.argv[2]); s,_=m.transcribe(X,word_timestamps=True,vad_filter=False,beam_size=1)
json.dump([[w.word.strip(),round(off+w.start,2),round(off+w.end,2)] for x in s for w in x.words],open(sys.argv[3],"w"))
