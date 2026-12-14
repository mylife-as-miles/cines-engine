#!/usr/bin/env python3
"""Put the script's spellings back where Whisper heard a word differently and the aligner could not match it one for one
(run after narrate_gemini.py --words, then node tools/film.js sync --force). Each rule replaces a run of heard words with
the script's words, sharing the run's time between them by letter count. Re-runnable: a rule that no longer matches is
skipped. Numpy-free; system python."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = [   # heard (case and punctuation ignored)            -> the script's words (with their punctuation)
    (['hand', 'drawn', 'style'],                                ['hand-drawn-style']),
    (['cdance', '2', '5', '4k'],                                ['Seedance', '2.5', '4K']),
    (['sea', 'dance', '2', '5', '4k'],                          ['Seedance', '2.5', '4K.']),
    (['30', 'second', '3d'],                                    ['thirty-second', '3D']),
    (['d', 'word', 'was'],                                      ['D-Word', 'was']),
    (['image', '2', '6'],                                       ['Image', '2.6,']),
    (['not', '0', '87', 'of'],                                  ['nought', 'point', 'eight', 'seven', 'of']),
]
key = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())


def main():
    p = os.path.join(ROOT, 'audio/vo/words.json')
    d = json.load(open(p))
    ws = d['words']
    for heard, want in RULES:
        n, i = len(heard), 0
        while i + n <= len(ws):
            if [key(w['w']) for w in ws[i:i + n]] == heard:
                run = ws[i:i + n]
                t0, t1, ch = run[0]['t0'], run[-1]['t1'], run[0]['chapter']
                # keep the last heard word's own times when both sides end on the same word (e.g. 'of', 'was', '3D')
                tail = key(want[-1]) == heard[-1]
                span_end = run[-2]['t1'] if tail else t1
                body = want[:-1] if tail else want
                L = [max(1, len(key(x))) for x in body]
                out, t = [], t0
                for x, l in zip(body, L):
                    dt = (span_end - t0) * l / sum(L)
                    out.append({'w': x, 't0': round(t, 3), 't1': round(t + dt, 3), 'chapter': ch})
                    t += dt
                if tail:
                    out.append(dict(run[-1], w=want[-1]))
                ws[i:i + n] = out
                print(f"{ch} {' '.join(w['w'] for w in run)!r} -> {' '.join(want)!r} at {t0:.2f} s")
                i += len(out)
            else:
                i += 1
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False)




def unstraddle():
    """A word that spans inserted air (script.json "air") is clipped to the air's edge: to its start if most of the word was
    spoken before the air, else its start moves to the air's end (Whisper's t0 runs back to the previous word)."""
    p = os.path.join(ROOT, 'audio/vo/words.json')
    d = json.load(open(p))
    L = json.load(open(os.path.join(ROOT, 'audio/vo/lines.json')))['lines']
    for ln in L:
        for at, s in ln.get('air', []):
            A = ln['start'] + at
            for w in d['words']:
                if w['t0'] < A < w['t1']:
                    if A - w['t0'] > 0.25:
                        w['t1'] = round(A, 3)
                    else:
                        w['t0'] = round(A + s, 3)
                    print(f"{w['w']!r} now {w['t0']:.3f}-{w['t1']:.3f} (air at {A:.3f} for {s} s)")
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False)


if __name__ == '__main__':
    main()
    unstraddle()
