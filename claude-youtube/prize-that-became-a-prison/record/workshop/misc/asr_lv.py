import wave, numpy as np, sys
from faster_whisper import WhisperModel
m=WhisperModel("Systran/faster-whisper-small.en", device="cpu", compute_type="int8", cpu_threads=2)
for p in sys.argv[1:]:
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a, vad_filter=True, beam_size=5)
    print("==",p); [print(f"[{s.start:5.1f}] {s.text.strip()}") for s in segs]
