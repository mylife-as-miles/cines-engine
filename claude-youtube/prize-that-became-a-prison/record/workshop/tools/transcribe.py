import json, sys, time, subprocess
import numpy as np
from faster_whisper import WhisperModel
def load(src):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32)
model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
for src, out in zip(sys.argv[1::2], sys.argv[2::2]):
    t0 = time.time()
    segs, info = model.transcribe(load(src), word_timestamps=True, vad_filter=True, beam_size=1)
    data = []
    for s in segs:
        data.append({"start": s.start, "end": s.end, "text": s.text.strip(),
                     "words": [[w.start, w.end, w.word] for w in (s.words or [])]})
    json.dump({"duration": info.duration, "segments": data}, open(out, "w"))
    print(src, "done in", round(time.time() - t0), "s", flush=True)
