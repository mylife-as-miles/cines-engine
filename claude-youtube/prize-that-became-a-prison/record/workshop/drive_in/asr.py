import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("Systran/faster-whisper-small.en", device="cpu", compute_type="int8", cpu_threads=4)
import wave, numpy as np
w = wave.open(sys.argv[1]); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
segs, info = m.transcribe(a, beam_size=3, vad_filter=True)
out = []
for s in segs:
    out.append(dict(start=round(s.start, 2), end=round(s.end, 2), text=s.text.strip()))
json.dump(out, open(sys.argv[2], "w"), indent=0)
with open(sys.argv[3], "w") as f:
    for s in out:
        f.write(f"[{int(s['start']//60):02d}:{s['start']%60:05.2f}] {s['text']}\n")
print(len(out), "segments")
