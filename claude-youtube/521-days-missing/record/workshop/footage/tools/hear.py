"""Words with times of a sound file: python hear.py FILE.wav OUT.json"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=3)
segs, info = m.transcribe(np.frombuffer(pcm, np.float32), beam_size=5, language='en', vad_filter=False, word_timestamps=True, condition_on_previous_text=False)
out = []
for s in segs:
    out.append({"t0": round(s.start, 2), "t1": round(s.end, 2), "text": s.text.strip(), "words": [[w.word.strip(), round(w.start, 2), round(w.end, 2), round(w.probability, 2)] for w in s.words]})
    print(f"{s.start:6.2f} {s.end:6.2f}  {s.text.strip()}")
json.dump(out, open(sys.argv[2], "w"), indent=0)
