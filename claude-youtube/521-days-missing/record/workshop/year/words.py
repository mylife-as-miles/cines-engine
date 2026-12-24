import wave,sys,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("Systran/faster-whisper-small.en",device="cpu",compute_type="int8",cpu_threads=1)
for p in sys.argv[1:]:
    w=wave.open(p); print(p,w.getframerate(),w.getnchannels(),w.getnframes()/w.getframerate())
    a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    s,_=m.transcribe(a,word_timestamps=True)
    for q in s: print(' '.join(f"{x.word.strip()}@{x.start:.2f}-{x.end:.2f}" for x in q.words))
