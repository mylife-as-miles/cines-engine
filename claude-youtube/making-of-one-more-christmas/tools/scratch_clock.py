#!/usr/bin/env python3
"""A stand-in narration clock, made from the script alone, so sequences can be built and style frames drawn before the
narration is voiced (a paid call that waits for the author's go on the script).

    python3 tools/scratch_clock.py            -> audio/vo/words.json ("source": "scratch clock") and out/vo/narration.wav
    node tools/film.js sync --force           -> film/words.js and film/vo_env.js on that clock

Each word gets a length from its letters, scaled so each chapter reads at 2.48 words a second, rests at commas and full
stops and each line's pause_after included (Leda's pace in the earlier explainer), with 1 s between chapters. The
wav is a soft noise burst per word, so FILM.Wend and the loudness envelope behave as they will on the real voice. The real
narration (tools/narrate_gemini.py, then --words) overwrites both files; nothing here is kept once it exists.
Numpy only, so it runs on the system python."""
import json, os, re, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, WPS, GAP, CHAPTER_GAP = 48000, 2.48, 0.06, 1.0


def main():
    S = json.load(open(os.path.join(ROOT, 'audio/vo/script.json')))
    lead = float(S.get('lead_s', 0))
    toks = []   # dicts: w, raw (length before scaling), rest (after the word, inside a line), ch, end_pause (line end only)
    for ln in S['lines']:
        ws = ln['text'].split()
        for j, w in enumerate(ws):
            last = j == len(ws) - 1
            letters = len(re.sub(r'[^A-Za-z0-9]', '', w)) or 1
            rest = 0.0 if last else 0.32 if w[-1] in '.?!' else 0.16 if w[-1] in ',;:' else 0.0
            toks.append({'w': w, 'raw': 0.10 + 0.052 * letters, 'rest': rest, 'ch': 'C%02d' % ln['chapter'],
                         'end_pause': float(ln.get('pause_after', 0.3)) + 0.3 if last else None})
    n = len(toks)
    # scale the words so that a chapter (words, rests and line pauses) reads at WPS, as the earlier explainer's Leda did
    # (3990 words in 1610.9 s of chapters, 2.48 words a second); only the gaps between chapters come on top
    pauses = sum(t['rest'] for t in toks) + GAP * n + sum(t['end_pause'] or 0 for t in toks)
    k = (n / WPS - pauses) / sum(t['raw'] for t in toks)
    words, t = [], lead
    for i, tk in enumerate(toks):
        d = tk['raw'] * k
        words.append({'w': tk['w'], 't0': round(t, 3), 't1': round(t + d, 3), 'chapter': tk['ch']})
        t += d + GAP + tk['rest']
        if tk['end_pause'] is not None:
            t += tk['end_pause']
            if i + 1 < n and toks[i + 1]['ch'] != tk['ch']:
                t += CHAPTER_GAP
    total = t + 0.5
    os.makedirs(os.path.join(ROOT, 'out/vo'), exist_ok=True)
    json.dump({'source': 'scratch clock (tools/scratch_clock.py): not the real narration', 'cuts_src_s': [], 'words': words},
              open(os.path.join(ROOT, 'audio/vo/words.json'), 'w'), indent=0)
    rng = np.random.default_rng(7)
    a = np.zeros(int(total * SR), np.float32)
    for wd in words:
        i0, i1 = int(wd['t0'] * SR), int(wd['t1'] * SR)
        m = i1 - i0
        env = np.ones(m, np.float32)
        f = min(int(0.02 * SR), m // 2)
        if f:
            env[:f] = np.linspace(0, 1, f)
            env[-f:] = np.linspace(1, 0, f)
        a[i0:i1] += rng.standard_normal(m).astype(np.float32) * 0.12 * env
    with wave.open(os.path.join(ROOT, 'out/vo/narration.wav'), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes())
    chs = {}
    for wd in words:
        chs.setdefault(wd['chapter'], [wd['t0'], wd['t1']])[1] = wd['t1']
    for c, (s0, s1) in chs.items():
        print(f'{c} {s0:7.2f} -> {s1:7.2f}  ({s1 - s0:5.1f} s)')
    print(f'scratch clock: {n} words, narration ends {total:.1f} s; with the 8 s end screen {total + 8:.1f} s '
          f'({(total + 8) / 60:.2f} min)')


if __name__ == '__main__':
    main()
