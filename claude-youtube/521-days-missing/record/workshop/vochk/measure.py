import sys, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
D = '/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/'
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
def band(x, sr, lo, hi):
    if len(x) < 64: return 0.0
    X = np.abs(np.fft.rfft(x * np.hanning(len(x))))**2; f = np.fft.rfftfreq(len(x), 1/sr)
    return float(X[(f>=lo)&(f<hi)].sum())
for f in sys.argv[1:]:
    a, sr = sf.read(D + f + '.wav')
    pcm = __import__('subprocess').run(['ffmpeg','-v','error','-i',D+f+'.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm, np.float32),
                           beam_size=5, language='en', word_timestamps=True, condition_on_previous_text=False)
    print('==', f)
    for s in segs:
        for w in s.words:
            x = a[int(w.start*sr):int(w.end*sr)]
            tail = a[max(int(w.end*sr)-int(0.09*sr), 0):int(w.end*sr)+int(0.03*sr)]
            hf = band(tail, sr, 2500, 8000) / max(1e-9, band(tail, sr, 80, 8000))
            rms = 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
            print(f'  {w.start:6.2f}-{w.end:6.2f} {w.word:16s} p={w.probability:.2f} rms={rms:6.1f}dB tailHF={hf:.2f}')
