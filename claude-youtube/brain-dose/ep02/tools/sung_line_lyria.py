#!/usr/bin/env python3
"""Nora's sung line from Lyria 4 (Gemini API), billed $0.10 per request.

  plan         print the request; spends nothing
  sing --go    ONE request; logged in audio/sung/takes/requests.jsonl; a refusal is logged and never retried

Lyria 4 cannot make a clip shorter than about 45 seconds and takes no written notes, so the prompt asks
for the same line several times in one unaccompanied recording. The line is then cut out and its pitch
and timing are set to the score locally (tools/sung_fit.py).
The key never appears here: the session's network proxy adds it for generativelanguage.googleapis.com.
"""
import argparse, base64, json, os, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
TAKES = os.path.join(HERE, '..', 'audio', 'sung', 'takes')
LEDGER = os.path.join(TAKES, 'requests.jsonl')
URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
MODEL = 'lyria-4'

PROMPT = """A 45-second a cappella recording of ONE solo female voice, completely unaccompanied.
No instruments at all: no piano, no guitar, no pads, no drums, no bass. No backing vocals, no harmony, no choir, no humming underneath, no reverb, no echo.

The singer is a shy, untrained woman in her late twenties, singing a short lullaby line to herself, softly and plainly, close to a phone microphone in a small, quiet, dead bedroom at night. Bone-dry, intimate, a little unsteady. No vibrato, no belting, no pop styling, no runs.

D major, 72 BPM, 4/4. The tune is very simple and the same every time: "Lit-tle boat" climbs D, E, G; "car-ry me" goes A, G, E; then "home" is one long held D, the note she started on. Six short notes in one bar, then "home" held for three beats.

She sings the same single line four times, exactly the same way each time, with about three seconds of complete silence after each one. Nothing else is sung and nothing else is heard.

[0:00 - 0:10] She sings the line once, gently. Silence.
[0:10 - 0:20] She sings the line again. Silence.
[0:20 - 0:32] She sings the line again, a touch more nervous. Silence.
[0:32 - 0:45] She sings the line a last time; her voice trembles slightly on the long note of "home". Silence to the end.

[Verse]
Little boat, carry me home.

[Verse]
Little boat, carry me home.

[Verse]
Little boat, carry me home.

[Verse]
Little boat, carry me home.
"""


def body():
    return {'model': MODEL, 'input': PROMPT, 'store': True,
            'response_format': {'type': 'audio', 'mime_type': 'audio/wav'}}


def log(row):
    os.makedirs(TAKES, exist_ok=True)
    row['at'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    with open(LEDGER, 'a') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['plan', 'sing'])
    ap.add_argument('--go', action='store_true')
    ap.add_argument('--tag', default='nora28_lyria_a')
    a = ap.parse_args()
    if a.cmd == 'plan' or not a.go:
        print(json.dumps(body(), indent=1)); print('(nothing sent; `sing --go` sends ONE request at $0.10)'); return
    h = {'Content-Type': 'application/json', 'Api-Revision': '2026-05-20', 'x-goog-api-key': 'set-by-proxy'}
    req = urllib.request.Request(URL, data=json.dumps(body()).encode(), method='POST', headers=h)
    row = {'tag': a.tag, 'model': MODEL, 'usd': 0.10}
    try:
        with urllib.request.urlopen(req, timeout=420) as r:
            d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        row.update(usd=0, status=e.code, failed=e.read()[:700].decode('utf-8', 'replace')); log(row)
        print('REFUSED', e.code, row['failed']); print('nothing is retried'); return
    texts, n = [], 0
    for st in d.get('steps', []):
        if st.get('type') != 'model_output':
            continue
        for c in st.get('content', []):
            if c.get('type') == 'audio' and c.get('data'):
                ext = 'wav' if 'wav' in (c.get('mime_type') or '') else 'mp3'
                name = f'{a.tag}{"" if n == 0 else "_" + str(n)}.{ext}'; n += 1
                with open(os.path.join(TAKES, name), 'wb') as f:
                    f.write(base64.b64decode(c['data']))
                row.setdefault('files', []).append(name)
            elif c.get('type') == 'text' and c.get('text'):
                texts.append(c['text'])
    row.update(status=200, interaction_id=d.get('id'), state=d.get('status'), text='\n'.join(texts)[:3000], usage=d.get('usage'))
    log(row)
    print(json.dumps({k: v for k, v in row.items() if k != 'text'}, indent=1)); print('--- model text ---'); print(row['text'])
    if not row.get('files'):
        print('NO AUDIO in the response; keys:', list(d.keys()), json.dumps(d)[:800])


if __name__ == '__main__':
    main()
