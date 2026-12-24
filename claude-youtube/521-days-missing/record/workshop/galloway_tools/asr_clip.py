# Transcribe a short span of a film's sound with word times (a check that lines land where the cut puts them).
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
src, t0, d = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(d), '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
segs, _ = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2).transcribe(np.frombuffer(raw, np.float32), beam_size=1)
for s in segs: print(f"{t0 + s.start:6.2f}-{t0 + s.end:6.2f}  {s.text.strip()}")
