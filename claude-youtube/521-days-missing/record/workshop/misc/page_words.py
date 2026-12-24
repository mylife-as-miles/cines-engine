# Word times for the page shots' lines (seconds into each line's wav), for gfx3/shots_page.py.
import json, sys, wave
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("Systran/faster-whisper-small.en", device="cpu", compute_type="int8", cpu_threads=2)
out = {}
for lid in sys.argv[1:]:
    w = wave.open(f"audio/vo/scratch/v2/{lid.replace('.', '_')}.wav"); sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
    if sr != 16000: a = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    segs, _ = m.transcribe(a, word_timestamps=True, beam_size=5)
    out[lid] = [(round(x.start, 3), round(x.end, 3), x.word.strip()) for s in segs for x in s.words]
    print(lid, " ".join(f"{t0:.2f}:{wd}" for t0, t1, wd in out[lid]), flush=True)
json.dump(out, open(sys.argv[0].replace(".py", ".json"), "w"), indent=0)
