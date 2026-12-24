"""Fit duration ~ phonemes + sentence stops + clause breaks on an audition, predict each chapter at speed 1.0, and
choose per-chapter speeds to hit the target paced wpm (Kokoro's speed scales durations about linearly)."""
import json, re, sys, warnings; warnings.filterwarnings('ignore')
import numpy as np
from kokoro import KPipeline
aud = json.load(open(sys.argv[1])); lines = json.load(open(sys.argv[2])); voice_lang = sys.argv[3]
TGT = {'00': 160, '01': 160, '02': 160, '03': 157, '04': 157, '05': 153, '06': 152, '07': 130, '08': 126, '09': 128}
def feats(ph):
    core = re.sub(r'[^\wɐ-˿ᴀ-ᶿˈˌːʰ]', '', ph.replace(' ', ''))
    return [len(re.sub('[ˈˌ]', '', core)), len(re.findall(r'[.?!]', ph)), len(re.findall(r'[,:;—–]', ph)), 1.0]
X = np.array([feats(a['phonemes']) for a in aud]); y = np.array([a['duration'] for a in aud])
coef, *_ = np.linalg.lstsq(X, y, rcond=None)
pred = X @ coef
print('fit coef (s/phoneme, s/stop, s/clause, s/line):', np.round(coef, 4), ' max err', round(float(np.max(np.abs(pred - y))), 2), 's')
p = KPipeline(lang_code=voice_lang, model=False, repo_id='hexgrad/Kokoro-82M')
speeds = {}
for ch in sorted({l['chapter'] for l in lines}):
    ls = [l for l in lines if l['chapter'] == ch]
    dur = 0
    for l in ls:
        t = l['text'].replace('Baiyun', '[Baiyun](/bˌIjˈun/)')
        _, toks = p.g2p(t)
        ph = ''.join((tk.phonemes or '') + (' ' if tk.whitespace else '') for tk in toks)
        dur += float(np.array(feats(ph)) @ coef)
    words = sum(len(l['text'].split()) for l in ls)
    gaps = 0.35 * sum(1 for l in ls[:-1] if l['pause_after'] == 0.35)
    # at speed s, speech scales by 1/s; paced wpm = 60 w / (dur/s + gaps)
    w = TGT[ch]; s = dur / (60 * words / w - gaps)
    speeds[ch] = round(s, 2)
    print(ch, 'words', words, 'pred speech@1.0', round(dur, 1), 'paced wpm@1.0', round(60 * words / (dur + gaps), 1), '-> target', w, 'speed', speeds[ch])
print(json.dumps(speeds))
