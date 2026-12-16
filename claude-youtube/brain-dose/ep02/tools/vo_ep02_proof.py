#!/usr/bin/env python3
"""Brain Dose Ep02 narration, v3: the F2 proof. Run from claude-youtube/brain-dose/ep02 with the earshot venv python:
    $EP tools/vo_ep02_proof.py [vo.wav lines.json out.json]     (default: audio/vo/vo.wav, audio/vo/lines.json,
                                                                  audio/vo/proof.json)
Each picked take, resampled 24 -> 48 kHz (polyphase, x2), mapped onto the track by cross-correlation:
an anchor (the take's loudest 200 ms, searched over the whole line), then every 10 ms block (5 ms hop) of take audio
whose sample peak is at or above -40 dB re the take's peak, searched forward and backward from the anchor within
-1.5..+0.5 s (forward) or -0.5..+1.5 s (backward) of the last block's lag, in order (a block may not map before the one
before it). A block is in the track if its normalised correlation there is >= 0.95. F6's softened clicks are undone
(each one's gain curve is in lines.json: cut_db and fade_ms; where two meet the deeper gain holds, as soften_clicks
applies them) before the search, so a softened click counts as present. A block that is not there whole is
looked for in 2.5 ms pieces at the lag of the mapped blocks either side of it: there under a fade (an edit's, or the
line's own 10 ms fade-in or 40 ms fade-out: each piece is the take under a gain that changes linearly across it, a
least-squares fit of [take, take x ramp] whose correlation with the track is >= 0.95 and whose gain is not negative; its
level is given), or removed. A block can only be removed where the track does not hold it at all."""
import sys, json, os
sys.dont_write_bytecode = True
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, resample_poly
EP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))   # brain-dose/ep02
a_ = sys.argv[1:] or [os.path.join(EP, 'audio/vo/vo.wav'), os.path.join(EP, 'audio/vo/lines.json'), os.path.join(EP, 'audio/vo/proof.json')]
trk, lj, outp = a_[0], a_[1], a_[2]
Y, SR = sf.read(trk, dtype='float64'); L = json.load(open(lj))
env = np.ones(len(Y))
for e in L.get('clicks', {}).get('done', []):    # each softened click's own depth and ramps (cut_db, fade_ms; v3's: 12 dB, 5 ms);
    i0, i1 = int(round(e['t0'] * SR)), int(round(e['t1'] * SR)); f = int(round(e.get('fade_ms', 5.0) / 1000 * SR))   # where two
    g = 10 ** (-e.get('cut_db', 12.0) / 20); ramp = g + (1 - g) * 0.5 * (1 + np.cos(np.linspace(0, np.pi, f)))     # meet, the
    env[i0 - f:i0] = np.minimum(env[i0 - f:i0], ramp); env[i0:i1] = np.minimum(env[i0:i1], g)                       # deeper
    env[i1:i1 + f] = np.minimum(env[i1:i1 + f], ramp[::-1])                                                         # holds
Yu = Y / env
B, H = int(0.010 * SR), int(0.005 * SR)
out = {'method': __doc__, 'lines': {}}; allmiss = 0
for r in L['lines']:
    x, sr0 = sf.read(os.path.join(EP, r['take']), dtype='float64')
    a = resample_poly(x, SR // sr0, 1) if sr0 != SR else x
    pk = np.max(np.abs(a)); thr = pk * 10 ** (-40 / 20)
    s0, s1 = int((r['file_t0'] - 0.3) * SR), int((r['file_t1'] + 0.3) * SR); T = Yu[s0:s1]

    def best(blk, lo, hi):
        n = len(blk); lo, hi = max(0, lo), min(len(T) - n, hi)
        if hi < lo: return -1.0, None
        seg = T[lo:hi + n]; c = fftconvolve(seg, blk[::-1], 'valid')
        we = np.convolve(seg ** 2, np.ones(n), 'valid')       # the track's energy under the block at each lag (no cumsum cancellation)
        eb = float(np.dot(blk, blk)); ok = we > eb * 1e-3        # a place 30 dB quieter than the block cannot be it (gains are within 10 dB)
        rho = np.where(ok, c / np.sqrt(np.where(ok, we, 1.0) * eb), 0.0)
        k = int(np.argmax(rho)); return float(rho[k]), lo + k
    e2 = np.convolve(a ** 2, np.ones(int(0.2 * SR)), 'valid'); ia = int(np.argmax(e2))
    ca, pa = best(a[ia:ia + int(0.2 * SR)], 0, len(T)); lag0 = pa - ia
    blocks = [i for i in range(0, len(a) - B + 1, H) if np.max(np.abs(a[i:i + B])) >= thr]
    res = {}
    for direction in (1, -1):
        seq = [i for i in blocks if i >= ia] if direction == 1 else [i for i in blocks if i < ia][::-1]
        lag = lag0; lastp = None
        for i in seq:
            blk = a[i:i + B]
            lo, hi = (i + lag - int(1.5 * SR), i + lag + int(0.5 * SR)) if direction == 1 else (i + lag - int(0.5 * SR), i + lag + int(1.5 * SR))
            if lastp is not None:
                if direction == 1: lo = max(lo, lastp)
                else: hi = min(hi, lastp)
            c, p = best(blk, lo, hi); res[i] = (c, p)
            if c >= 0.95: lag = p - i; lastp = p
    good = sorted((i, p - i) for i, (c, p) in res.items() if c >= 0.95)
    miss = []
    for i, (c, p) in sorted(res.items()):
        if c >= 0.95: continue
        m = {'take_s': round(i / SR, 3), 'peak_db_re_take_peak': round(float(20 * np.log10(np.max(np.abs(a[i:i + B])) / pk)), 1), 'corr': round(c, 3)}
        # is it there under a fade? 2.5 ms pieces at the lag of the nearest mapped block before and after it
        lags = [lg for j, lg in good if j < i][-1:] + [lg for j, lg in good if j > i][:1]
        sub = int(0.0025 * SR); verdict = 'removed'
        for lg in lags:
            okp, lv = True, []
            for q in range(i, i + B, sub):
                pa_ = a[q:q + sub]; pt_ = T[q + lg:q + lg + sub] if 0 <= q + lg and q + lg + sub <= len(T) else np.zeros(sub)
                if np.max(np.abs(pa_)) < thr: continue
                # the take under a gain that changes linearly across the piece (a fade is a ramp; 2.5 ms of any fade is
                # nearly straight): least squares on [take, take * k], the fit's correlation with the track >= 0.95
                ept = float(np.dot(pt_, pt_))
                if ept <= 1e-18: okp = False; break
                kk = np.linspace(0.0, 1.0, len(pa_)); A = np.stack([pa_, pa_ * kk], 1)
                coef = np.linalg.lstsq(A, pt_, rcond=None)[0]; gain = coef[0] + coef[1] * kk
                rho = float(np.sqrt(max(0.0, 1 - float(np.sum((pt_ - A @ coef) ** 2)) / ept)))
                if rho < 0.95 or gain.min() < -0.01 * max(1e-9, abs(gain).max()): okp = False; break
                lv.append(20 * np.log10(np.linalg.norm(pt_) / np.linalg.norm(pa_) + 1e-20))
            if okp and lv:
                verdict = f'present at {(i + lg) / SR + r["file_t0"] - 0.3:.3f} s, under a fade (level across it {min(lv):+.1f} to {max(lv):+.1f} dB re the take)'; break
        m['verdict'] = verdict; miss.append(m)
    worst = min(c for c, p in res.values())
    out['lines'][r['id']] = {'take': r['take'], 'anchor_corr': round(ca, 4), 'blocks_checked': len(blocks), 'missing': miss, 'worst_corr': round(worst, 4)}
    allmiss += sum(m['verdict'] == 'removed' for m in miss)
    print(r['id'], r['take'].split('/')[-1], 'anchor %.4f' % ca, 'blocks', len(blocks), 'below 0.95', len(miss), 'removed', sum(m['verdict'] == 'removed' for m in miss), 'worst %.4f' % worst, [(m['take_s'], m['peak_db_re_take_peak'], m['verdict'][:60]) for m in miss][:12], flush=True)
print('TOTAL blocks removed (not present even under a fade):', allmiss)
out['removed_blocks'] = allmiss
json.dump(out, open(outp, 'w'), indent=1)
