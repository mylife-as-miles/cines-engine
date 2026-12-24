import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
size = sys.argv[1]
m = WhisperModel(size, device="cpu", compute_type="int8")
for p in sys.argv[2:]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    segs, info = m.transcribe(a, language="en", vad_filter=False, word_timestamps=True, condition_on_previous_text=False)
    print("==", size, p.split("/")[-1])
    for s in segs:
        print(f"  {s.start:6.2f}-{s.end:6.2f}  nospeech={s.no_speech_prob:.2f} logp={s.avg_logprob:.2f}  {s.text.strip()}")
