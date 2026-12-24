# Transcribe a long talk with faster-whisper small.en on the CPU, ten minutes at a time (decoded by ffmpeg, so the
# venv's PyAV is not used), writing timestamped lines as it goes.
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
start = int(sys.argv[3]) if len(sys.argv) > 3 else 0   # resume from this second (a multiple of CH)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=3)
CH = 600
with open(out, 'w') as f:
    for t0 in range(start, int(dur) + 1, CH):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(CH), '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
        a = np.frombuffer(raw, np.float32)
        if len(a) < 16000: break
        segs, _ = m.transcribe(a, beam_size=1, vad_filter=True, condition_on_previous_text=False)
        for s in segs:
            t = t0 + s.start
            f.write(f"[{int(t//3600)}:{int(t%3600//60):02d}:{int(t%60):02d}] {s.text.strip()}\n"); f.flush()
        print('chunk', t0, flush=True)
print('done')
