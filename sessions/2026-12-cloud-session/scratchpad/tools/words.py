import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
size, path, off = sys.argv[1], sys.argv[2], float(sys.argv[3])
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(off), "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, dtype=np.float32)
m = WhisperModel(size, device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, language="en", vad_filter=False, word_timestamps=True, condition_on_previous_text=False,
                       initial_prompt=(sys.argv[4] if len(sys.argv) > 4 else None))
print("==", size, "offset", off)
for s in segs:
    for w in s.words:
        print(f"  {w.start + off:6.2f}-{w.end + off:6.2f}  p={w.probability:.2f}  {w.word.strip()}")
