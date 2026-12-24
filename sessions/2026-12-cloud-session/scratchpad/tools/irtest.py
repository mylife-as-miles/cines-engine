import sys, numpy as np, soundfile as sf
from scipy import signal
sys.path.insert(0, '/home/user/cines-engine/ai-film/twelve/tools')
import score_dsp as D
SR = 48000

def image_early(L=(42.0, 17.0, 16.0), src=(9.0, 8.0, 3.0), lis=(31.0, 6.5, 1.7), order=5, refl=0.86, c=343.0, ear=0.17):
    """early reflections of a stone nave by the image-source method, per ear (left/right a head apart)"""
    out = []
    for e in (-ear / 2, ear / 2):
        li = (lis[0], lis[1] + e, lis[2])
        taps = []
        rng = range(-order, order + 1)
        for nx in rng:
            for ny in rng:
                for nz in rng:
                    o = abs(nx) + abs(ny) + abs(nz)
                    if o > order: continue
                    def img(n, s, Lk):
                        return n * Lk + (s if n % 2 == 0 else Lk - s)
                    p = (img(nx, src[0], L[0]), img(ny, src[1], L[1]), img(nz, src[2], L[2]))
                    d = np.sqrt(sum((p[k] - li[k]) ** 2 for k in range(3)))
                    taps.append((d / c, refl ** o / d, o))
        out.append(taps)
    return out

def church_v2(rt=5.2, seed=7, lp=3800.0, hp=60.0, early_db=-2.0):
    late = D.church_ir(rt=rt, seed=seed, lp=lp, hp=hp, predelay=0.0)
    n = len(late)
    E = image_early()
    t0 = min(t for t, g, o in E[0])
    ir = np.zeros((n, 2))
    rng = np.random.default_rng(seed)
    for ch in range(2):
        for t, g, o in E[ch]:
            i = int((t - t0) * SR)
            if i < n:
                ir[i, ch] += g * (1 if o == 0 else rng.choice([-1, 1]) * rng.uniform(0.7, 1.0))
        # each bounce darker: a gentle low-pass on the early part
    ir = signal.sosfilt(signal.butter(1, 5000, 'lowpass', fs=SR, output='sos'), ir, axis=0)
    direct = np.abs(ir[:int(0.003 * SR)]).max()
    ir[:int(0.003 * SR)] = 0                      # the dry path carries the direct sound
    e_end = int(0.12 * SR)
    fade = np.ones(n); fade[int(0.06 * SR):e_end] = np.linspace(1, 0, e_end - int(0.06 * SR)); fade[e_end:] = 0
    early = ir * fade[:, None]
    early /= np.sqrt(np.sum(early ** 2, axis=0, keepdims=True)) + 1e-12
    # late tail starts building at ~40 ms
    lt = np.concatenate([np.zeros((int(0.035 * SR), 2)), late])[:n]
    out = lt + D.lin(early_db) * early
    out /= np.sqrt(np.sum(out ** 2, axis=0, keepdims=True)) + 1e-12
    return out.astype(np.float32)

if __name__ == '__main__':
    ir = church_v2()
    sf.write('/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/demo/ir_v2.wav', ir, SR)
    sf.write('/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/demo/ir_v1.wav', D.church_ir(), SR)
    # organ chord dry from the bank, wet through each IR at the current organ defaults
    import json
    sys.path.insert(0, '/home/user/cines-engine/ai-film/twelve/tools')
    import score_render as R
    bank = R.Bank('/home/user/cines-engine/ai-film/twelve/audio/score/bank/bank.json')
    for inst, notes, dry, send, lp in (('organ', (50, 53, 57, 64), 0.4, 1.0, 2600), ('cello', (45,), 1.0, 0.8, None)):
        buf = np.zeros((14 * SR, 2), dtype=np.float32)
        for m in notes:
            ev = {"t": 0.5, "dur": 8.0, "inst": inst, "midi": m, "vel": 0.6, "attack": 0.3, "release": 1.0}
            y, st, s, d = R.render_note(bank, ev, np.random.default_rng(m))
            R.add(buf, y, st)
        for name, irx in (('v1', D.church_ir()), ('v2', ir)):
            wet = D.convolve(buf, irx)[:len(buf)]
            mix = buf * dry + wet * send
            sf.write('/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/demo/irt_%s_%s.wav' % (inst, name), mix / np.abs(mix).max() * 0.5, SR)
