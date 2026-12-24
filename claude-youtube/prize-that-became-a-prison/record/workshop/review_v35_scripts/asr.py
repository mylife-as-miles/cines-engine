import sys, wave, numpy as np
from faster_whisper import WhisperModel
path, out = sys.argv[1], sys.argv[2]
w = wave.open(path, 'rb')
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
m = WhisperModel("Systran/faster-whisper-small.en", device="cpu", compute_type="int8", cpu_threads=2)
segs, info = m.transcribe(a, beam_size=5, word_timestamps=False, vad_filter=False, condition_on_previous_text=False)
with open(out, 'w') as f:
    for s in segs:
        line = f"[{int(s.start//60)}:{s.start%60:05.2f} - {int(s.end//60)}:{s.end%60:05.2f}] {s.text.strip()}"
        f.write(line + "\n"); f.flush()
