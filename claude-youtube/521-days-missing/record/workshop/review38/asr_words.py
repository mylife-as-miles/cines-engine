import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
src, t0, d = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(d), '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
segs, _ = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2).transcribe(np.frombuffer(raw, np.float32), beam_size=1, word_timestamps=True)
for s in segs:
    for w in s.words: print(f"{t0 + w.start:6.2f}-{t0 + w.end:6.2f} {w.word}")
