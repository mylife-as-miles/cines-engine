"""Gemini TTS (voice Leda) per narration line, in parallel. Same request as making-of-cines-engine/tools/narrate_gemini.py.
The proxy supplies the key; a dummy header is sent."""
import base64, json, sys, urllib.request, urllib.error, concurrent.futures as cf, subprocess
P = sys.argv[1]
S = json.load(open(P + '/tools/script.json'))
URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
MODEL = 'gemini-3.8-flash-tts'
def tts(ln):
    body = {'model': MODEL, 'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': S['voice']}]},
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': ln['text'],
                       'annotations': [{'type': 'speech_metadata', 'style': S['style']}]}]}]}
    h = {'Content-Type': 'application/json', 'x-goog-api-key': 'dummy'}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method='POST', headers=h)
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        return ln['id'], 'HTTP %d %s' % (e.code, e.read()[:300])
    bl = [c for st in r.get('steps', []) if st.get('type') == 'model_output' for c in st.get('content', []) if c.get('type') == 'audio']
    if not bl: return ln['id'], 'noaudio ' + json.dumps(r)[:300]
    raw = base64.b64decode(bl[-1]['data']); mime = bl[-1].get('mime_type', '')
    out = P + '/out/vo/%s.wav' % ln['id']
    if 'wav' in mime:
        open(out, 'wb').write(raw)
    else:
        rate = 24000
        if 'rate=' in mime: rate = int(mime.split('rate=')[1].split(';')[0])
        subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(rate),'-ac','1','-i','-',out], input=raw, check=True)
    return ln['id'], 'ok ' + mime
with cf.ThreadPoolExecutor(9) as ex:
    for i, s in ex.map(tts, S['lines']): print(i, s, flush=True)
