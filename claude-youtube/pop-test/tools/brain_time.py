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
    if all('line' in e for e in W):            # Sound's alignment carries line ids: use it as it is
        out = [{'w': e['w'], 't0': float(e['t0']), 't1': float(e['t1']), 'line': e['line']} for e in W]
        lines = {}
        for e in out:
            a = lines.setdefault(e['line'], [e['t0'], e['t1']]); a[1] = max(a[1], e['t1'])
        return out, lines, 'audio/vo/words.json'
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

def Wi(lid, word, n=1):
    c = 0
    for i, e in enumerate(words):
        if e['line'] == lid and norm(e['w']) == norm(word):
            c += 1
            if c == n: return i
    return None
def W(lid, word, n=1, edge='t0'):
    """time of the n-th occurrence of `word` in line `lid`"""
    i = Wi(lid, word, n)
    if i is None: raise SystemExit(f'no word {word!r} in {lid}')
    return words[i][edge]

D = lambda s: int(round(s * 12))           # seconds -> drawing
end_ = lambda lid: LT[lid][1]
start = lambda lid: LT[lid][0]

# ---------------------------------------------------------------- the beats
T = {}
T['buzz'], T['drop'] = -20, -14              # Dex already has the phone in his lap
T['fade1'] = Din(W('B02', 'mostly'))         # round 4: the dissolve starts ON "Mostly."
T['fade2'] = D(W('B03', 'phubbing'))         # legs
T['phub'] = [D(W('B03', 'phone')), D(W('B03', 'an'))]
T['fade3'] = D(W('B03', 'ordinary'))         # all but the mouth
g0, g1 = Din(GAG['B03'][0]), Dout(GAG['B03'][1])            # the mm-hmm window (Lena asks)
T['lenaAsk'] = [g0, g0 + 8]
T['mmhm'] = [g0 + 4, g0 + 6]
T['mmhmHold'] = max(2, g1 - (g0 + 6))
T['glanceEach'] = [D(W('B04', 'phubbed')), D(W('B04', 'heard'))]
w0 = Din(GAG['B04'][0]) + 1                 # the potato theft, inside its window
T['glanceDex'] = [D(W('B04', 'heard')), w0 - 1]
for k, v in dict(windup=0, reach=1, spear=3, lift=5, spudApex=6, back=7, chomp=8, snap=9).items(): T[k] = w0 + v
T['chewLen'] = 30
# the study: one overhead cutaway from "In one experiment" to the end of B06; small hand moves on words
T['study'] = [Din(W('B05', 'in')), D(start('B07')) - 1]
T['st'] = {'m1': D(W('B05', 'experiment,', edge='t1')),     # left: a hand drifts to its phone
           'b0': D(W('B05', 'people')),                     # right: a roll lifted from the basket
           'b1': D(W('B05', 'friends')),                    #        passed across
           'b2': D(W('B05', 'family,')),                    #        taken home
           'm3': D(W('B05', 'phones')),                     # left: a fork put down for the phone
           's0': D(W('B05', 'put')),                        # right: a fork into the shared dish
           's1': D(W('B05', 'away.', edge='t1')),           #        the potato comes home
           'buzz': D(W('B06', 'distracted,')),              # left: a phone buzzes
           'eat': D(W('B06', 'enjoyed'))}                   # right: the plates are emptier
T['src'] = [T['study'][0] + 2, D(end_('B06') + .3)]
T['lean'] = D(W('B07', 'grandma'))
T['ask'] = D(W('B07', 'asks'))
T['askText'] = '?'
T['squint'] = D(W('B07', 'question'))
T['lookUp'] = D(W('B07', "can't"))
# Dex's own murmur after Grandma's question: in the pause after "question" if the read leaves one,
# otherwise as the button after "answer.", at the head of the pop window
qi = Wi('B07', 'question')
gap = words[qi + 1]['t0'] - words[qi]['t1'] if qi is not None and qi + 1 < len(words) else 0
pw0, pw1 = Din(GAG['B07'][0]), Dout(GAG['B07'][1])
if qi is not None and gap >= .45:
    m = Din(words[qi]['t1'] + .06); T['mmhmB'] = [m, m + 2]; T['mmhmBHold'] = max(2, Dout(words[qi + 1]['t0']) - (m + 2))
    T['toss'] = pw0; T['murmur'] = 'gap after "question"'
else:
    T['mmhmB'] = [pw0, pw0 + 2]; T['mmhmBHold'] = 2; T['toss'] = pw0 + 4; T['murmur'] = 'head of the pop window'
T['bowl'], T['squash'], T['pop'] = T['toss'] + 3, T['toss'] + 5, T['toss'] + 6
T['turnSmear'], T['turn'] = T['pop'] + 5, T['pop'] + 6
if T['turn'] >= pw1: T['turnSmear'], T['turn'] = T['pop'] + 4, T['pop'] + 5   # squeeze the turn into the window
T['look'] = D(W('B08', 'dex'))               # the narrator names him: Dex looks at us, deadpan
T['dessert'] = D(W('B08', 'here.'))         # the dessert lands on "here."
T['push'] = T['dessert'] - 2
T['endExpr'] = 'smile'
T['end'] = D(DUR) if DUR else D(end_('B08') + 2.4)
T['cutTwo'] = D(start('B07')) - 1
# still windows: everything but the phones, Biscuit's breathing and Mo's chewing holds
T['still'] = [[0, T['fade1']], [T['snap'] + 1, Dout(GAG['B04'][1])], [T['dessert'] + 6, T['end'] + 1]]
# the voice's full-stop pauses (>= 0.6 s between words) are deadpan stillness too
for a, b in zip(words, words[1:]):
    if b['t0'] - a['t1'] >= .6: T['still'].append([Din(a['t1']), Dout(b['t0'])])
T['still'].sort()
# every gag inside its window
assert Din(GAG['B03'][0]) <= T['lenaAsk'][0] and T['mmhm'][1] + T['mmhmHold'] <= Dout(GAG['B03'][1]) + 1
assert Din(GAG['B04'][0]) <= T['windup'] and T['snap'] < Dout(GAG['B04'][1])
assert pw0 <= T['toss'] and T['turn'] < pw1, (T['toss'], T['turn'], GAG['B07'])
order = [T['drop'], T['fade1'], T['fade2'], T['fade3'], T['mmhm'][0], T['windup'], T['snap'], T['study'][0], T['st']['m1'], T['st']['b0'], T['st']['b1'],
         T['st']['b2'], T['st']['s0'], T['st']['s1'], T['st']['buzz'], T['st']['eat'], T['study'][1], T['lean'], T['ask'], T['mmhmB'][0], T['toss'], T['pop'], T['turn'], T['look'], T['push'], T['end']]
assert order == sorted(order), order

# ---------------------------------------------------------------- the camera (scene units; output 1920x1080)
WIDE = [1, 960, 540]
TWO = [1.5, 1225, 590]
T['cam'] = [{'d': 0, 'a': WIDE}, {'d': T['cutTwo'], 'a': TWO}, {'d': T['pop'], 'a': WIDE}]   # the study cutaway sits between the first two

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
print({k: (v if not isinstance(v, (int, float)) else round(v / 12, 2)) for k, v in T.items() if k not in ('cam', 'still', 'st')}); print('study moves', {k: round(v / 12, 2) for k, v in T['st'].items()})
