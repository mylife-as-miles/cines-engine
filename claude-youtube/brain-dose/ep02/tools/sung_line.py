#!/usr/bin/env python3
"""Nora's sung line ("Little boat, carry me home") from Eleven Music.

  plan                      print the request body; spends nothing
  sing --go [--seeds ...]   one request per seed; every request is logged in
                            audio/sung/takes/requests.jsonl before anything else happens
  balance                   the account's credit counter (free call)

The key never appears here: the session's network proxy adds it to requests
for api.elevenlabs.io. A request that is refused is logged and nothing is retried.
"""
import argparse, json, os, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
TAKES = os.path.join(HERE, '..', 'audio', 'sung', 'takes')
LEDGER = os.path.join(TAKES, 'requests.jsonl')
API = 'https://api.elevenlabs.io'
MODEL = 'music_v2_5'
LINE = 'Little boat, carry me home.'
DURATION_MS = 8000          # the line itself is 5.83 s at 72 BPM (one bar + three beats)

POSITIVE = [
    'a cappella female vocals',
    'one solo unaccompanied voice, nothing else',
    'lullaby',
    'soft, plain, untrained singing, a shy woman in her late twenties',
    "close-mic'd vocal, recorded on a phone in a quiet bedroom",
    'bone-dry, dead room',
    'D major',
    '72 BPM, slow and simple',
    'tender, slightly unsteady on the last long note',
]
NEGATIVE = ['instruments', 'piano', 'guitar', 'drums', 'pads', 'backing vocals', 'harmony',
            'choir', 'reverb', 'heavy vibrato', 'belting', 'pop production']


def body(seed, store):
    b = {
        'model_id': MODEL,
        'seed': seed,
        'composition_plan': {'chunks': [{
            'text': '[Verse]\n' + LINE,
            'duration_ms': DURATION_MS,
            'positive_styles': POSITIVE,
            'negative_styles': NEGATIVE,
        }]},
    }
    if store:
        b['store_for_inpainting'] = True
    return b


def call(path, data=None, timeout=300):
    h = {'xi-api-key': 'set-by-proxy', 'Content-Type': 'application/json'}
    req = urllib.request.Request(API + path, data=(json.dumps(data).encode() if data is not None else None),
                                 method='POST' if data is not None else 'GET', headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def balance():
    s, _, raw = call('/v1/user/subscription', timeout=40)
    d = json.loads(raw) if s == 200 else {}
    return {k: d.get(k) for k in ('tier', 'status', 'character_count', 'character_limit')}


def log(row):
    os.makedirs(TAKES, exist_ok=True)
    row['at'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    with open(LEDGER, 'a') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['plan', 'sing', 'balance'])
    ap.add_argument('--go', action='store_true')
    ap.add_argument('--seeds', type=int, nargs='+', default=[11, 23, 37])
    ap.add_argument('--store', action='store_true', help='ask the service to keep the song so a later take can be conditioned on it')
    ap.add_argument('--tag', default='nora28')
    a = ap.parse_args()
    if a.cmd == 'balance':
        print(json.dumps(balance())); return
    if a.cmd == 'plan' or not a.go:
        print(json.dumps(body(a.seeds[0], a.store), indent=1)); print('seeds', a.seeds, '(nothing sent; add --go to spend)'); return
    before = balance(); print('before', before)
    for seed in a.seeds:
        b = body(seed, a.store)
        st, hd, raw = call('/v1/music?output_format=mp3_48000_192', b)
        row = {'tag': a.tag, 'seed': seed, 'model': MODEL, 'duration_ms': DURATION_MS, 'store': a.store, 'status': st}
        if st != 200:
            row['failed'] = raw[:600].decode('utf-8', 'replace'); log(row)
            print('REFUSED', st, row['failed']); print('stopping; nothing is retried'); break
        name = f'{a.tag}_s{seed}.mp3'
        with open(os.path.join(TAKES, name), 'wb') as f:
            f.write(raw)
        row.update(file=name, bytes=len(raw), song_id=hd.get('song-id') or hd.get('Song-Id'),
                   headers={k: v for k, v in hd.items() if k.lower() in ('song-id', 'character-cost', 'request-id', 'content-type')})
        log(row); print('ok', name, len(raw), row['headers'])
    after = balance(); print('after', after)
    if before.get('character_count') is not None and after.get('character_count') is not None:
        used = after['character_count'] - before['character_count']
        log({'tag': a.tag, 'credits_used_this_run': used, 'before': before, 'after': after}); print('credits used', used)


if __name__ == '__main__':
    main()
