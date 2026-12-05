"""Fetch the CC0 recordings the foley is cut from (Freesound HQ previews), check them and decode them.

  python3 -I tools/fetch_cc0.py        -> audio/gen/cc0_<id>.wav (48 kHz mono; audio/gen/*.wav stays out of git)

audio/sfx/sources.json lists each recording: Freesound id, author, title, page, preview URL, licence as Freesound
listed it (CC0 1.0, checked 2026-12-05) and the SHA-256 of the preview MP3. A download whose hash differs is refused.
Each MP3 is downloaded into a fresh temporary folder and only decoded by ffmpeg (no code is run from it).
"""
import hashlib, json, os, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'audio', 'sfx', 'sources.json')
GEN = os.path.join(ROOT, 'audio', 'gen')


def main():
    os.makedirs(GEN, exist_ok=True)
    bad = []
    for s in json.load(open(SRC)):
        dst = os.path.join(GEN, f"cc0_{s['id']}.wav")
        if os.path.exists(dst) and '--force' not in sys.argv: continue
        tmp = tempfile.mkdtemp(prefix=f"cc0_{s['id']}_"); mp3 = os.path.join(tmp, 'preview.mp3')
        req = urllib.request.Request(s['preview'], headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=60).read()
        h = hashlib.sha256(data).hexdigest()
        if h != s['sha256_preview']:
            print(f"{s['id']}: checksum differs ({h[:12]} != {s['sha256_preview'][:12]}), skipped"); bad.append(s['id']); continue
        open(mp3, 'wb').write(data)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', '48000', '-c:a', 'pcm_f32le', dst], check=True)
        print(f"{s['id']:>7} {s['user']}: {s['title']}  -> {os.path.relpath(dst, ROOT)}")
    if bad: sys.exit(1)


if __name__ == '__main__':
    main()
