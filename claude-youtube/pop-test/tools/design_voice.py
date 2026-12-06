#!/usr/bin/env python3
"""Design a narrator voice with Gemini voice design (gemini-3.8-flash-tts), then voice a few test lines with it.

The key comes from GEMINI_API_KEY, or from the environment's network secret, which adds x-goog-api-key for
generativelanguage.googleapis.com on the way out (then this script never sees it).

  python3 design_voice.py create            # create the voices in VARIANTS (skips any whose display_name already exists)
  python3 design_voice.py speak             # voice LINES with every created voice
  python3 design_voice.py list
"""
import base64, json, os, sys, time, urllib.request, urllib.error, wave

BASE = 'https://generativelanguage.googleapis.com/v1beta'
MODEL = 'gemini-3.8-flash-tts'
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio', 'voice')
STATE = os.path.join(HERE, 'voices.json')

DESCRIPTION = (
    "A calm, articulate man in his late 20s to early 30s with a warm, slightly dry baritone and subtle vocal texture, "
    "speaking like an observant essayist sharing a quiet realization over coffee. Conversational, unhurried and grounded, "
    "with crisp diction that is never broadcast-polished, zero hype, and natural downward inflections at the end of thoughts."
)
VARIANTS = [
    {'key': 'us', 'display_name': 'Quiet Essayist (US)', 'language_code': 'en-US'},
    {'key': 'gb', 'display_name': 'Quiet Essayist (GB)', 'language_code': 'en-GB'},
]
STYLE = 'conversational and unhurried, like a quiet realization shared over coffee'
LINES = [
    ('L1', "Here's something I noticed the other day. Everyone at the table was holding a phone, and nobody was holding a conversation."),
    ('L2', "It's not that we stopped caring. It's that caring got quieter, and the notifications got louder."),
    ('L3', "So maybe the trick isn't to switch everything off. Maybe it's just to look up, once, and actually stay there. See you in the next one."),
]


def call(method, path, body=None):
    h = {'Content-Type': 'application/json'}
    key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if key:
        h['x-goog-api-key'] = key
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(4):
        req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='replace')
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(4 * 2 ** attempt); continue
            sys.exit(f'{method} {path} -> HTTP {e.code}: {msg[:800]}')
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(4 * 2 ** attempt); continue
            sys.exit(f'{method} {path} -> {e}')


def save_audio(b64, mime, path):
    raw = base64.b64decode(b64)
    if mime and ('wav' in mime or raw[:4] == b'RIFF'):
        open(path, 'wb').write(raw)
    else:  # raw 16-bit PCM, e.g. audio/L16;codec=pcm;rate=24000
        rate = 24000
        for part in (mime or '').split(';'):
            if part.strip().startswith('rate='):
                rate = int(part.strip()[5:])
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)
    return path


def load_state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def cmd_list():
    r = call('GET', '/voices?type=prompted')
    for v in r.get('voices', []):
        print(v.get('id'), '|', v.get('display_name'), '|', v.get('language_code'))
    return r.get('voices', [])


def cmd_create():
    state = load_state()
    existing = {v.get('display_name'): v for v in call('GET', '/voices?type=prompted').get('voices', [])}
    for var in VARIANTS:
        if var['display_name'] in existing:
            state[var['key']] = {'id': existing[var['display_name']]['id'], **var}
            print('exists:', var['display_name'], existing[var['display_name']]['id']); continue
        body = {'store': True, 'voice': {
            'model': MODEL, 'type': 'prompted', 'display_name': var['display_name'], 'gender': 'male',
            'language_code': var['language_code'], 'prompted': {'input': DESCRIPTION}}}
        r = call('POST', '/voices', body)
        vid = r.get('id')
        state[var['key']] = {'id': vid, **var}
        sa = r.get('sample_audio') or {}
        if sa.get('data'):
            save_audio(sa['data'], sa.get('mime_type'), os.path.join(HERE, f"preview_{var['key']}.wav"))
        print('created:', var['display_name'], vid, '| keys:', sorted(r.keys()))
        json.dump(state, open(STATE, 'w'), indent=2)
    json.dump({**state, 'description': DESCRIPTION, 'model': MODEL}, open(STATE, 'w'), indent=2)


def cmd_speak():
    state = load_state()
    for var in VARIANTS:
        v = state.get(var['key'])
        if not v:
            continue
        for lid, text in LINES:
            out = os.path.join(HERE, f"{var['key']}_{lid}.wav")
            if os.path.exists(out):
                continue
            body = {'model': MODEL, 'response_format': {'type': 'audio'},
                    'generation_config': {'speech_config': [{'voice': v['id']}]},
                    'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': text,
                              'annotations': [{'type': 'speech_metadata', 'style': STYLE}]}]}]}
            r = call('POST', '/interactions', body)
            aud = None
            for st in r.get('steps', []):
                if st.get('type') == 'model_output':
                    for c in st.get('content', []):
                        if c.get('type') == 'audio':
                            aud = c
            if not aud:
                sys.exit('no audio in response: ' + json.dumps(r)[:600])
            save_audio(aud['data'], aud.get('mime_type'), out)
            print('voiced', out, aud.get('mime_type'))


if __name__ == '__main__':
    {'create': cmd_create, 'speak': cmd_speak, 'list': cmd_list}[sys.argv[1] if len(sys.argv) > 1 else 'list']()
