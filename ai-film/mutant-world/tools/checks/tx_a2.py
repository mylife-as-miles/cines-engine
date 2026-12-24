import sys, soundfile as sf
from faster_whisper import WhisperModel
a, sr = sf.read(sys.argv[1], dtype="float32")
for name in ["small", "medium"]:
    m = WhisperModel(name, device="cpu", compute_type="int8")
    segs, info = m.transcribe(a, language="ja", vad_filter=False, word_timestamps=False)
    print("==", name)
    for s in segs:
        print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}")
