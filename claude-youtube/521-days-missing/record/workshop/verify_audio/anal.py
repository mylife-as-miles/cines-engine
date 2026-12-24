import json, subprocess, sys
import numpy as np
SR = 48000
O = "/home/user/cines-engine/claude-youtube/521-days-missing/out/audio/"


def rd(p, ch=1):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    return x


def env(x, w=0.05):
    h = int(w * SR); k = len(x) // h
    return 10 * np.log10((x[:k * h].astype(np.float64).reshape(k, h) ** 2).mean(1) + 1e-14)


narr = rd(O + "verify_score_narration.flac")
score = rd(O + "verify_score_without_narration.flac")
beds = rd(O + "verify_beds_without_narration.flac")
mix = rd(O + "verify_ch01_02.wav", 2).reshape(-1, 2)
en, es, eb = env(narr), env(score), env(beds)
print("len s", len(narr) / SR, len(score) / SR, len(mix) / SR)
# speaking windows
spk = en > -50
print("narr median while speaking", np.median(en[spk]))
print("score median while speaking", np.median(es[spk & (es > -90)]))
print("beds median while speaking", np.median(eb[spk]))
# pumping: score level changes > 3 dB within 1 s while voice speaking within 2 s either side
d = es[20:] - es[:-20]   # 1 s difference
idx = np.where(np.abs(d) > 4)[0]
print("score 1s swings >4dB at (s):", sorted(set(np.round(idx * 0.05, 0)))[:80])
# stop-downs: min score level in windows
for a, b in ((15.68, 17.12), (135.98, 136.93)):
    seg = score[int(a * SR):int(b * SR)]
    print("stopdown", a, b, "score peak", float(np.abs(seg).max()) if len(seg) else None)
    sb = beds[int(a * SR):int(b * SR)]
    print("   beds rms dB", 20 * np.log10(np.sqrt((sb.astype(np.float64) ** 2).mean()) + 1e-12))
# mix peaks and silence
print("mix sample peak dBFS", 20 * np.log10(np.abs(mix).max()))
blk = int(0.05 * SR); k = len(mix) // blk
rm = 20 * np.log10(np.sqrt((mix[:k * blk].astype(np.float64) ** 2).reshape(k, blk * 2).mean(1)) + 1e-12)
print("quietest 50ms window dBFS", rm.min(), "at", rm.argmin() * 0.05)
print("windows under -70 dBFS:", int((rm < -70).sum()))
# lowest 1s mix rms in tail/end
# voice onsets vs speech
np.save("$WORK/verify_audio/env.npy", np.stack([en[:len(es)], es[:len(en)], eb[:min(len(en),len(eb))]]) if len(en)==len(es)==len(eb) else en)
# score around Among Us 14-19 s, 0.1s steps
for t in np.arange(13.0, 20.0, 0.25):
    i = int(t / 0.05)
    print(f"{t:5.2f} narr {en[i]:6.1f} score {es[i]:6.1f}")
