#!/usr/bin/env python3
"""Resolve the Brain Dose sample's picture timing from word anchors and write it into src/SF_pop.html.

Source of word times: audio/vo/words.json ([{w,t0,t1}], optionally with a line id) when it exists,
otherwise an estimate built from the takes' speech lengths (audio/vo/check.json) and the script's pauses.
Everything is written as drawings (12 a second) between the BRAIN_TIMING markers.
"""
import json, os, re, sys, wave, difflib

ROOT = '/home/user/cines-pop/claude-youtube/pop-test'
PAGE = f'{ROOT}/src/SF_pop.html'
SCRIPT = json.load(open(f'{ROOT}/design/brain_sample_script.json'))
WORDS = f'{ROOT}/audio/vo/words.json'
LINES = [l['id'] for l in SCRIPT['lines']]
TEXT = {l['id']: l['text'] for l in SCRIPT['lines']}
PAUSE = {p['after']: p['s'] for p in SCRIPT['pauses']}

def toks(s):
    return [w for w in (re.sub(r"[^\w'\-]+", ' ', s.lower().replace('’', "'")).split()) if w.strip("-'")]

def norm(w):
    return re.sub(r"[^a-z0-9]", '', w.lower())

# ---------------------------------------------------------------- word times
def estimate():
    chk = json.load(open(f'{ROOT}/audio/vo/check.json'))['lines']
    t, out, lines = 0.6, [], {}
    for lid in LINES:
        if lid in chk:
            sp = chk[lid]['takes'][0]['speech_s']
        else:
            w = wave.open(f'{ROOT}/audio/vo/takes/{lid}_t1.wav'); sp = w.getnframes() / w.getframerate() - .35
        raw = TEXT[lid].split()
        pun = [(.38 if re.search(r'[.:]$', w) else .22 if w.endswith(',') else 0) for w in raw]
        pun[-1] = 0
        wt = [len(norm(w)) + 2 for w in raw]
        k = (sp - sum(pun)) / sum(wt)
        t0 = t
        for w, p, q in zip(raw, pun, wt):
            out.append({'w': w, 't0': round(t, 3), 't1': round(t + q * k, 3), 'line': lid})
            t += q * k + p
        lines[lid] = [round(t0, 3), round(t, 3)]
        t += .55 + PAUSE.get(lid, 0)
    return out, lines, 'estimate (takes t1, 0.55 s gaps + script pauses)'

def load_words():
    W = json.load(open(WORDS))
    if isinstance(W, dict):
        W = W.get('words') or W.get('items') or next(v for v in W.values() if isinstance(v, list))
    script = [(lid, w) for lid in LINES for w in toks(TEXT[lid])]
    out, j = [], 0
    for lid, w in script:                       # greedy forward alignment with a small look-ahead
        best, bi = 0, None
        for k in range(j, min(j + 4, len(W))):
            r = difflib.SequenceMatcher(None, norm(w), norm(W[k]['w'])).ratio()
            if (W[k].get('line') or W[k].get('id') or lid) != lid: r *= .5
            if r > best: best, bi = r, k
        if bi is None or best < .5:
            raise SystemExit(f'cannot align "{w}" ({lid}) near words.json[{j}]')
        out.append({'w': w, 't0': float(W[bi]['t0']), 't1': float(W[bi]['t1']), 'line': lid}); j = bi + 1
    lines = {}
    for e in out:
        a = lines.setdefault(e['line'], [e['t0'], e['t1']]); a[1] = max(a[1], e['t1'])
    return out, lines, 'audio/vo/words.json'

words, LT, SRC = load_words() if os.path.exists(WORDS) else estimate()
GAG = {}
LJ = f'{ROOT}/audio/vo/lines.json'
if os.path.exists(LJ):
    J = json.load(open(LJ))
    for l in J['lines']:
        LT[l['id']] = [l['speech_t0'], l['speech_t1']]
        if 'pause_after' in l: GAG[l['id']] = [l['pause_after']['t0'], l['pause_after']['t1']]
    DUR = J['duration']; SRC += ' + audio/vo/lines.json'
else:
    DUR = None
    for lid, s_ in PAUSE.items(): GAG[lid] = [LT[lid][1] + .2, LT[lid][1] + .2 + s_]
import math
Din = lambda s: int(math.ceil(s * 12 - 1e-6))   # first drawing inside a window that opens at s
Dout = lambda s: int(math.floor(s * 12 + 1e-6)) # first drawing at or after a window that closes at s is excluded

def W(lid, word, n=1, edge='t0'):
    """time of the n-th occurrence of `word` in line `lid`"""
    c = 0
    for e in words:
        if e['line'] == lid and norm(e['w']) == norm(word):
            c += 1
            if c == n: return e[edge]
    raise SystemExit(f'no word {word!r} in {lid}')

D = lambda s: int(round(s * 12))           # seconds -> drawing
end_ = lambda lid: LT[lid][1]
start = lambda lid: LT[lid][0]

# ---------------------------------------------------------------- the beats
T = {}
T['buzz'], T['drop'] = -20, -14              # Dex already has the phone in his lap
T['fade1'] = D(W('B02', 'mostly') + .22)     # "Mostly." -> the hands go
T['fade2'] = D(W('B03', 'phubbing'))         # legs
T['phub'] = [D(W('B03', 'phone')), D(W('B03', 'an'))]
T['fade3'] = D(W('B03', 'ordinary'))         # all but the mouth
g0, g1 = Din(GAG['B03'][0]), Dout(GAG['B03'][1])            # the mm-hmm window
T['lenaAsk'] = [g0, g0 + 8]
T['mmhm'] = [g0 + 4, g0 + 6]
T['mmhmHold'] = max(2, g1 - (g0 + 6))
T['glanceEach'] = [D(W('B04', 'phubbed')), D(W('B04', 'heard'))]
w0 = Din(GAG['B04'][0]) + 1                 # the potato theft, inside its window
T['glanceDex'] = [D(W('B04', 'heard')), w0 - 1]
for k, v in dict(windup=0, reach=1, spear=3, lift=5, spudApex=6, back=7, chomp=8, snap=9).items(): T[k] = w0 + v
T['chewLen'] = 30
T['src'] = [D(W('B05', 'experiment')), D(end_('B06') + .3)]
T['wiggle'] = [D(W('B06', 'distracted')), D(start('B07')) - 1]
T['lean'] = D(W('B07', 'grandma'))
T['ask'] = D(W('B07', 'asks'))
T['askText'] = '?'
T['squint'] = D(W('B07', 'question'))
T['mmhmB'] = [D(W('B07', 'mm-hmm')), D(W('B07', 'mm-hmm')) + 2]
T['lookUp'] = D(W('B07', "can't"))
T['toss'] = Din(GAG['B07'][0])             # the pop group sits inside the pop window
T['bowl'], T['squash'], T['pop'] = T['toss'] + 3, T['toss'] + 5, T['toss'] + 6
T['turnSmear'], T['turn'] = T['pop'] + 5, T['pop'] + 6
T['look'] = D(W('B08', 'dex'))               # the narrator names him: Dex looks at us, deadpan
T['dessert'] = D(W('B08', 'here.'))         # the dessert lands on "here."
T['push'] = T['dessert'] - 2
T['endExpr'] = 'smile'
T['end'] = D(DUR) if DUR else D(end_('B08') + 2.4)
# still windows: everything but the phone, Biscuit's breathing and Mo's chewing holds
T['still'] = [[0, T['fade1']], [T['snap'] + 1, Dout(GAG['B04'][1])], [D(start('B06')) - 1, D(start('B07')) - 1], [T['dessert'] + 6, T['end'] + 1]]
# the voice's full-stop pauses (>= 0.6 s between words) are deadpan stillness too
for a, b in zip(words, words[1:]):
    if b['t0'] - a['t1'] >= .6: T['still'].append([Din(a['t1']), Dout(b['t0'])])
T['still'].sort()
# every gag inside its window
assert Din(GAG['B03'][0]) <= T['lenaAsk'][0] and T['mmhm'][1] + T['mmhmHold'] <= Dout(GAG['B03'][1]) + 1
assert Din(GAG['B04'][0]) <= T['windup'] and T['snap'] < Dout(GAG['B04'][1])
assert Din(GAG['B07'][0]) <= T['toss'] and T['turn'] < Dout(GAG['B07'][1]), (T['toss'], T['turn'], GAG['B07'])
for k in ('fade1', 'fade2', 'fade3', 'windup', 'lean', 'ask', 'toss', 'pop', 'turn', 'push'):
    pass
order = [T['drop'], T['fade1'], T['fade2'], T['fade3'], T['mmhm'][0], T['windup'], T['snap'], T['lean'], T['ask'], T['toss'], T['pop'], T['turn'], T['look'], T['push'], T['end']]
assert order == sorted(order), order

# ---------------------------------------------------------------- the camera (scene units; output 1920x1080)
WIDE = [1, 960, 540]
PUSH = [1.24, 1090, 600]
CLOSE = [1.85, 1060, 610]
TWO = [1.5, 1225, 590]
cam = [
    {'d': 0, 'a': WIDE},
    {'d': D(W('B05', 'in')), 'a': WIDE, 'b': PUSH, 'to': D(end_('B05') + .4)},   # slow push-in
    {'d': D(start('B06')) - 1, 'a': CLOSE},                                          # cut: Dex's plate
    {'d': D(start('B07')) - 1, 'a': TWO},                                            # cut: Rosa and Dex
    {'d': T['pop'], 'a': WIDE},                                                      # cut wide on the pop
]
T['cam'] = cam

lines_d = {k: [round(v[0], 3), round(v[1], 3)] for k, v in LT.items()}
lines_d['gags'] = {k: [round(a, 3), round(b, 3)] for k, (a, b) in GAG.items()}
block = ('// BRAIN_TIMING: generated by brain_time.py from ' + SRC + '. Do not edit by hand.\n'
         f"const BRAIN_SRC={json.dumps(SRC)};\n"
         f"const BRAIN_LINES={json.dumps(lines_d)};\n"
         f"const TB={json.dumps(T, separators=(',', ':'))};\n"
         '// /BRAIN_TIMING')
s = open(PAGE).read()
s2, n = re.subn(r'// BRAIN_TIMING:.*?// /BRAIN_TIMING', lambda m: block, s, flags=re.S)
if n != 1: raise SystemExit('markers not found')
open(PAGE, 'w').write(s2)
print(SRC); print('end', T['end'] / 12, 's'); print(json.dumps(lines_d))
print({k: (v if not isinstance(v, (int, float)) else round(v / 12, 2)) for k, v in T.items() if k not in ('cam', 'still')})
