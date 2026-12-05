"""Find, fetch and check the CC0 recordings some of the foley is cut from (Freesound HQ previews).

  python3 -I tools/fetch_cc0.py search "crowd ooh" [N]   -> prints the CC0 results (id, author, length, title);
                                                           caches them in audio/gen/fs_search.json
  python3 -I tools/fetch_cc0.py add ID [ID ...]          -> checks the sound's page lists CC0, downloads its HQ preview,
                                                           records author, title, page, preview URL and SHA-256 in
                                                           audio/sfx/sources.json, decodes it to audio/gen/cc0_<id>.wav
  python3 -I tools/fetch_cc0.py                          -> (re)fetch every recording in audio/sfx/sources.json, refusing
                                                           any whose SHA-256 differs; audio/gen/*.wav stays out of git

Adapted from claude-youtube/stitch-test/tools/fetch_cc0.py (search and add are new). Freesound's pages and previews are
untrusted data: pages are only searched with regular expressions, each MP3 goes into a fresh temporary folder and is
only decoded by ffmpeg. Run with `python3 -I`.
"""
import hashlib, html, json, os, re, subprocess, sys, tempfile, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'audio', 'sfx', 'sources.json')
GEN = os.path.join(ROOT, 'audio', 'gen')
CACHE = os.path.join(GEN, 'fs_search.json')
UA = {'User-Agent': 'Mozilla/5.0'}


def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def search(q, n=15):
    url = 'https://freesound.org/search/?' + urllib.parse.urlencode({'q': q, 'f': 'license:"Creative Commons 0"'})
    s = get(url).decode('utf-8', 'replace'); out = []
    for m in re.finditer(r'class="bw-player"(.*?)tabindex', s, re.S):
        blk = m.group(1); f = lambda k: (re.search(r'data-' + k + r'="([^"]*)"', blk) or [None, ''])[1]
        sid = f('sound-id')
        if not sid: continue
        out.append({'id': int(sid), 'user': html.unescape(f('username')), 'title': html.unescape(f('title')), 'duration_s': round(float(f('duration') or 0), 2),
                    'preview': f('mp3').replace('-lq.mp3', '-hq.mp3'), 'page': f"https://freesound.org/people/{f('username')}/sounds/{sid}/", 'query': q})
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    for e in out: cache[str(e['id'])] = e
    os.makedirs(GEN, exist_ok=True); json.dump(cache, open(CACHE, 'w'), indent=1)
    for e in out[:n]: print(f"{e['id']:>7} {e['duration_s']:7.2f} s  {e['user'][:18]:18s} {e['title'][:80]}")


def decode(data, dst):
    tmp = tempfile.mkdtemp(prefix='cc0_'); mp3 = os.path.join(tmp, 'preview.mp3'); open(mp3, 'wb').write(data)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', '48000', '-c:a', 'pcm_f32le', dst], check=True)


def add(ids):
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    src = json.load(open(SRC)) if os.path.exists(SRC) else []; have = {s['id'] for s in src}
    for i in ids:
        e = cache.get(str(i))
        if not e: print(f'{i}: not in the search cache, search for it first'); continue
        page = get(e['page']).decode('utf-8', 'replace')
        if not re.search(r'creativecommons\.org/publicdomain/zero/1\.0|Creative Commons 0', page):
            print(f'{i}: its page does not list CC0, skipped'); continue
        data = get(e['preview']); h = hashlib.sha256(data).hexdigest()
        decode(data, os.path.join(GEN, f'cc0_{i}.wav'))
        ent = {'id': int(i), 'user': e['user'], 'title': e['title'], 'page': e['page'], 'preview': e['preview'],
               'licence': 'CC0 1.0 (Creative Commons 0, as listed on its Freesound page on 2026-12-05)', 'duration_s': e['duration_s'], 'sha256_preview': h}
        src = [s for s in src if s['id'] != int(i)] + [ent]
        print(f"{i:>7} {e['user']}: {e['title']}  -> audio/gen/cc0_{i}.wav  {'(replaced)' if int(i) in have else ''}")
    os.makedirs(os.path.dirname(SRC), exist_ok=True); json.dump(src, open(SRC, 'w'), indent=1)


def fetch_all():
    os.makedirs(GEN, exist_ok=True); bad = []
    for s in json.load(open(SRC)):
        dst = os.path.join(GEN, f"cc0_{s['id']}.wav")
        if os.path.exists(dst) and '--force' not in sys.argv: continue
        data = get(s['preview']); h = hashlib.sha256(data).hexdigest()
        if h != s['sha256_preview']:
            print(f"{s['id']}: checksum differs ({h[:12]} != {s['sha256_preview'][:12]}), skipped"); bad.append(s['id']); continue
        decode(data, dst); print(f"{s['id']:>7} {s['user']}: {s['title']}  -> {os.path.relpath(dst, ROOT)}")
    if bad: sys.exit(1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'search': search(a[1], int(a[2]) if len(a) > 2 else 15)
    elif a and a[0] == 'add': add([int(x) for x in a[1:]])
    else: fetch_all()
