import subprocess, sys, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
for f in sys.argv[1:]:
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    hop = 8000
    env = [20 * np.log10(np.sqrt(np.mean(pcm[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(pcm), hop)]
    print(f, 'dur', round(len(pcm) / 16000, 2), 'rms dB per 0.5 s:', ' '.join('%d' % e for e in env))
    segs, _ = m.transcribe(pcm, beam_size=5, language='en', word_timestamps=True, condition_on_previous_text=False)
    for s in segs:
        print('   %.2f-%.2f %s' % (s.start, s.end, s.text))
