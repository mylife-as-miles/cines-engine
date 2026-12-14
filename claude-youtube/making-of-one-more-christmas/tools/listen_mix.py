"""Listen to the finished mix with earshot, at the moments that matter: each music bed on the music stem, the
lowest-scoring bar-line splice, the quiet bed under "Where it falls short", the cold open's film sound, the voice over
the music in three chapters, a "Copy this" stop-down, and the end screen. earshot cannot judge taste: this says what it
hears, and the author's ears decide.

  /root/leonxlnx/earshot/.venv/bin/python tools/listen_mix.py [--name making_mix]     -> out/mix/listen.json
  (one process, so the models load once; about 3 minutes. Never at the same time as a render or a mix.)
"""
import json, os, sys
from earshot import api

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MIX = os.path.join(ROOT, 'out', 'mix')
AFRO = 'warm, playful African highlife background music with a bright clean guitar, kalimba, marimba and a shaker'
WANT = {'sly': AFRO, 'cheeky': AFRO,
        'organ': 'warm, light church organ music with a gentle guitar and a tambourine, sweet and uplifting',
        'steady': 'gentle, warm, steady fingerpicked acoustic guitar and kalimba, calm and reassuring',
        'close': 'warm, playful African highlife music with guitar and kalimba that ends on a final chord'}
NOT = ['a pop song with vocals', 'a person singing', 'people chanting', 'a choir singing', 'a heavy drum beat', 'dark, tense suspense music']
VOICE = 'a person talking over soft background music'
VOICE_ALTS = ['background music drowning out a voice', 'loud sound effects drowning out a voice', 'a person talking with no music', 'people chanting']


def short(r):
    """the parts of an earshot result worth keeping"""
    if isinstance(r, dict):
        keep = {k: r[k] for k in ('verdict', 'z', 'p_vs_alts', 'summary') if k in r}
        return keep or {k: v for k, v in r.items() if isinstance(v, (str, int, float))}
    return str(r)[:1500]


def main():
    A = sys.argv[1:]; name = A[A.index('--name') + 1] if '--name' in A else 'making_mix'
    wav = os.path.join(MIX, name + '.wav'); mus = os.path.join(MIX, 'stems', 'music.flac')
    R = json.load(open(os.path.join(MIX, 'report.json'))); T = R['total']; out = {'mix': name, 'beds': [], 'moments': []}
    seen = set()
    for m in R['music']:                                    # each bed once: its first span, 3-13 s past the turn
        if m['bed'] in seen or m['t1'] - m['t0'] < 14: continue
        seen.add(m['bed']); s0 = m['t0'] + 3.0; s1 = min(m['t1'] - 0.5, s0 + 10.0)
        r = api.match(mus, WANT[m['bed']], alts=NOT, start=s0, end=s1)
        out['beds'].append({'bed': m['bed'], 'take': m['take'], 'window': [round(s0, 2), round(s1, 2)], 'match': short(r)})
        print(m['bed'], out['beds'][-1]['window'], short(r), flush=True)
    # the lowest-scoring splice (the organ's join over its voice-like passage): describe the music either side
    bars = json.load(open(os.path.join(ROOT, 'audio', 'score', 'bars.json')))['beds']
    worst = min(((b, j) for b, v in bars.items() for j in v.get('joins', [])), key=lambda bj: bj[1]['score'])
    hits = [t for m in R['music'] if m['bed'] == worst[0] for t in m.get('splices_at', [])]
    moments = []
    if hits: moments.append((f"the {worst[0]} bed's weakest splice ({worst[1]['from_s']} -> {worst[1]['to_s']} s in the take, score {worst[1]['score']})", mus, hits[0] - 5, hits[0] + 5, None))
    c19 = next((m for m in R['music'] if m['bed'] == 'steady' and m['under_db'] > 14), None)
    if c19: moments.append(('C19 where it falls short: the quiet, simpler bed (music stem)', mus, c19['t0'] + 6, c19['t0'] + 16, WANT['steady']))
    moments.append(('the cold open: the D-Word clips with their own sound (mix)', wav, 0.0, 11.8, None))
    copy = next((m for m in R['music'] if m['fo'] == 0.5 and m['t1'] > 120), None)
    if copy: moments.append(('a "Copy this" stop-down and the next chapter coming in on a downbeat (mix)', wav, copy['t1'] - 3, copy['t1'] + 9, None))
    for lbl, t0 in (('voice over the organ (C03, how)', 80.0), ('voice over the cheeky bed (C11, the D-Word)', 565.0), ('voice over the steady bed (C17, how)', 900.0)):
        moments.append((lbl, wav, t0, t0 + 8, VOICE))
    moments.append(('the end screen: the closing take\'s last chord (mix)', wav, T - 8.0, T, WANT['close']))
    for lbl, f, s0, s1, q in moments:
        d = api.describe(f, start=max(0.0, s0), end=min(T, s1))
        row = {'what': lbl, 'file': os.path.relpath(f, ROOT), 'window': [round(s0, 2), round(s1, 2)], 'describe': short(d)}
        if q: row['match'] = short(api.match(f, q, alts=(VOICE_ALTS if q == VOICE else NOT), start=max(0.0, s0), end=min(T, s1)))
        out['moments'].append(row); print(lbl, row['window'], json.dumps(row)[:900], flush=True)
    json.dump(out, open(os.path.join(MIX, 'listen.json'), 'w'), indent=1, default=str)
    print('wrote out/mix/listen.json')


if __name__ == '__main__':
    main()
