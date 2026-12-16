#!/usr/bin/env python3
"""The score of Nora's line as a plain instrument clip, and Lyria 4 asked to sing it.

  guide           write audio/sung/guide/boat_guide.wav (the seven notes on a soft piano tone, five times); free
  plan            print the request without the audio; spends nothing
  sing --go       ONE request at $0.10: "re-perform this melody as a solo voice"; logged; a refusal is never retried

Score (page 8 of draft 02): D major, 4/4, 72 BPM.
  Lit D4 1/2 | tle E4 1/2 | boat G4 1 | car A4 1/2 | ry G4 1/2 | me E4 1 || home D4 3 | rest 1
"""
import argparse, base64, json, os, time, urllib.request, urllib.error
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SUNG = os.path.join(HERE, '..', 'audio', 'sung')
TAKES = os.path.join(SUNG, 'takes'); GUIDE = os.path.join(SUNG, 'guide', 'boat_guide.wav')
LEDGER = os.path.join(TAKES, 'requests.jsonl')
URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
SR, BPM = 44100, 72.0
BEAT = 60.0 / BPM
HZ = {'D4': 293.665, 'E4': 329.628, 'G4': 391.995, 'A4': 440.0}
SCORE = [('Lit', 'D4', .5), ('tle', 'E4', .5), ('boat', 'G4', 1), ('car', 'A4', .5), ('ry', 'G4', .5), ('me', 'E4', 1), ('home', 'D4', 3)]
LEAD_BEATS, CYCLE_BEATS, CYCLES = 1, 12, 5          # one beat in; the line every three bars; five times


def starts():
    """[(cycle, syllable, note, start_s, dur_s)] on the guide's timeline"""
    out = []
    for c in range(CYCLES):
        t = (LEAD_BEATS + c * CYCLE_BEATS) * BEAT
        for syl, note, beats in SCORE:
            out.append((c, syl, note, t, beats * BEAT)); t += beats * BEAT
    return out


def tone(hz, dur):
    """a soft piano-like note: a few partials, quick attack, slow decay, short release at the note's end"""
    n = int((dur + 0.25) * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, a, tau in ((1, 1.0, 2.2), (2, 0.42, 1.3), (3, 0.18, 0.8), (4, 0.08, 0.5), (5, 0.04, 0.35)):
        y += a * np.sin(2 * np.pi * hz * k * t * (1 + 0.00018 * k * k)) * np.exp(-t / tau)
    env = np.minimum(1, t / 0.006)
    rel = np.clip((dur + 0.22 - t) / 0.22, 0, 1)        # damper comes down just after the note's length
    return y * env * rel


def guide():
    total = (LEAD_BEATS + CYCLES * CYCLE_BEATS) * BEAT + 0.6
    y = np.zeros(int(total * SR) + SR)
    for _, _, note, t0, d in starts():
        w = tone(HZ[note], d); i = int(round(t0 * SR)); y[i:i + len(w)] += w
    y = y[:int(total * SR)]; y *= 0.5 / np.abs(y).max()
    os.makedirs(os.path.dirname(GUIDE), exist_ok=True); sf.write(GUIDE, y, SR, subtype='PCM_16')
    json.dump({'sr': SR, 'bpm': BPM, 'beat_s': BEAT, 'cycles': CYCLES, 'notes': [dict(cycle=c, syl=s, note=n, t0=round(a, 4), dur=round(d, 4)) for c, s, n, a, d in starts()]},
              open(GUIDE.replace('.wav', '.json'), 'w'), indent=1)
    print('guide', GUIDE, round(len(y) / SR, 2), 's; line starts at', [round((LEAD_BEATS + c * CYCLE_BEATS) * BEAT, 2) for c in range(CYCLES)])


def stamp(s):
    return f'{int(s // 60)}:{int(s % 60):02d}'


def prompt():
    st = [(LEAD_BEATS + c * CYCLE_BEATS) * BEAT for c in range(CYCLES)]
    lines = '\n'.join(f'[{stamp(a)} - {stamp(a + 6.7)}] She sings the line on the piano\'s notes. Then silence.' for a in st)
    return ("Re-perform this solo piano melody as ONE solo unaccompanied female voice, removing the piano completely.\n"
            "The voice sings exactly the piano's notes and rhythm on the same timeline, one syllable per note: "
            "\"Lit-tle boat, car-ry me home\". Seven notes, seven syllables: Lit, tle, boat, car, ry, me, then \"home\" held for the whole long last note. "
            "The piano plays the phrase five times; she sings it the same way each time and is silent in the gaps.\n\n"
            "The singer is a shy, untrained woman in her late twenties singing a lullaby line to herself, softly and plainly, close to a phone microphone "
            "in a small, quiet, dead bedroom at night. Bone-dry and intimate. No vibrato, no runs, no slides between notes, no belting, no pop styling.\n"
            "A cappella: no instruments, no piano, no pads, no percussion, no backing vocals, no harmony, no reverb, no echo. D major, 72 BPM, 4/4.\n\n"
            + lines + "\n\n" + '\n\n'.join(['[Verse]\nLittle boat, carry me home.'] * CYCLES) + '\n')


def log(row):
    os.makedirs(TAKES, exist_ok=True); row['at'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    with open(LEDGER, 'a') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['guide', 'plan', 'sing'])
    ap.add_argument('--go', action='store_true'); ap.add_argument('--tag', default='nora28_lyria_b')
    a = ap.parse_args()
    if a.cmd == 'guide':
        guide(); return
    if a.cmd == 'plan' or not a.go:
        print(prompt()); print('(nothing sent; `sing --go` sends ONE request at $0.10 with', os.path.basename(GUIDE), ')'); return
    b64 = base64.b64encode(open(GUIDE, 'rb').read()).decode()
    body = {'model': 'lyria-4', 'store': True, 'response_format': {'type': 'audio', 'mime_type': 'audio/wav'},
            'input': [{'type': 'text', 'text': prompt()}, {'type': 'audio', 'mime_type': 'audio/wav', 'data': b64}]}
    h = {'Content-Type': 'application/json', 'Api-Revision': '2026-05-20', 'x-goog-api-key': 'set-by-proxy'}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method='POST', headers=h)
    row = {'tag': a.tag, 'model': 'lyria-4', 'usd': 0.10, 'guide': os.path.basename(GUIDE)}
    try:
        with urllib.request.urlopen(req, timeout=420) as r:
            d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        row.update(usd=0, status=e.code, failed=e.read()[:700].decode('utf-8', 'replace')); log(row)
        print('REFUSED', e.code, row['failed']); print('nothing is retried'); return
    texts, n = [], 0
    for st in d.get('steps', []):
        for c in (st.get('content') or []) if st.get('type') == 'model_output' else []:
            if c.get('type') == 'audio' and c.get('data'):
                name = f'{a.tag}{"" if n == 0 else "_" + str(n)}.{"wav" if "wav" in (c.get("mime_type") or "") else "mp3"}'; n += 1
                open(os.path.join(TAKES, name), 'wb').write(base64.b64decode(c['data'])); row.setdefault('files', []).append(name)
            elif c.get('type') == 'text' and c.get('text'):
                texts.append(c['text'])
    row.update(status=200, interaction_id=d.get('id'), state=d.get('status'), text='\n'.join(texts)[:3000]); log(row)
    print(json.dumps({k: v for k, v in row.items() if k != 'text'}, indent=1)); print('--- model text ---'); print(row['text'][:1500])
    if not row.get('files'):
        print('NO AUDIO; keys', list(d.keys()), json.dumps(d)[:800])


if __name__ == '__main__':
    main()
