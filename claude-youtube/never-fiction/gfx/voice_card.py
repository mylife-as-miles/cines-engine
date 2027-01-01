"""A real person's words and the wave of their voice, as a transparent layer to lay over a finished shot (page: voice.html).

In the edit (any Python):
    sys.path.insert(0, "gfx"); import voice_card
    voice_card.layer("4.19", at, frames, "out.mov")        # row, and `at` as in the shot's "voice" entry in edit/cut.json: where the
                                                           # row's first sample stands on the shot's clock, in s (below 0: it began earlier)
or by hand:
    python3 gfx/voice_card.py layer 4.19 0.0 175 out.mov [--shot 4.19a]
    python3 gfx/voice_card.py listen 4.19                  # when each word is heard -> gfx/voice_words.json (done by itself the first time)
    python3 gfx/voice_card.py still 4.19 SECOND out.png [--bg picture.png]

The layer is QuickTime RLE with alpha, 1920x1080, 24 fps, exactly `frames` long. Lay it on after the grade and the grain. One clock runs
through all shots of a row, so words stand still over a cut. The recording and its piece come from edit/real.json ({row: {file, from, to}});
the line breaks and the side from gfx/voice_rows.json; a word's time can be set by hand in gfx/voice_words.json ("set": {"27 her": 9.53}).
Only what the voice says is ever shown: no name, no source, no quotation marks. The word times need faster-whisper, local and free.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT, OLD, WORDS = HERE.parent, HERE.parents[1] / "521-days-missing/tools", HERE / "voice_words.json"
sys.path[:0] = [str(HERE), str(OLD)]
import voice_plan as VP  # noqa: E402
import voice_words as VW  # noqa: E402
EARS = os.environ.get("EARSPY", "/root/venv-checks/bin/python")
FPS = 24
load = lambda f, d: json.loads(Path(f).read_text()) if Path(f).exists() else d


def said(row):
    """The words of a row as the page shows them; they must be the script's."""
    flat = lambda s: "".join(c for c in s.lower().replace("’", "'") if c.isalnum())
    pages = load(HERE / "voice_rows.json", {})[row]["pages"]; w = " ".join(pages).replace("/", " ").replace("*", "").split(); own = [q["say"] for q in load(ROOT / "script/script.json", {})["rows"] if q["id"] == row][0]
    if flat("".join(w)) not in flat(own): raise SystemExit(f"{row}: voice_rows.json and the script do not say the same:\n  {' '.join(w)}\n  {own}")
    return pages, w


def recording(row, real=None):
    """The row's piece of its recording as a sound file of its own."""
    r = (real or load(ROOT / "edit/real.json", {}))[row]; f = ROOT / "out/gfx/voice" / f"{row}.wav"; f.parent.mkdir(parents=True, exist_ok=True); src = r["file"] if os.path.isabs(r["file"]) else ROOT / r["file"]
    key = json.dumps([str(src), r["from"], r["to"], os.path.getmtime(src)]); k = f.with_suffix(".key")
    if not f.exists() or not k.exists() or k.read_text() != key:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(r["from"]), "-to", str(r["to"]), "-i", str(src), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(f)], check=True); k.write_text(key)
    return f, key


def listen(row, real=None):
    """When each word is heard: a recogniser gives the places, the recording itself corrects them (the last film's tools/voice_words.py)."""
    import wave
    import numpy as np
    f, key = recording(row, real); _, text = said(row); w = wave.open(str(f)); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    code = ("import sys,json,subprocess\nimport numpy as np\nfrom faster_whisper import WhisperModel\n"
            "x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout,np.float32)\nq=np.zeros(8000,np.float32)\n"      # half a second of silence on both sides: no word is cut
            "s,_=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2).transcribe(np.concatenate([q,x,q]),beam_size=5,language='en',vad_filter=False,condition_on_previous_text=False,word_timestamps=True,initial_prompt=sys.argv[2])\n"
            "print(json.dumps([[q.word.strip(),round(q.start-.5,3),round(q.end-.5,3)] for p in s for q in p.words]))")
    heard = json.loads(subprocess.run([EARS, "-I", "-c", code, str(f), " ".join(text)], capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]); words, missed = VW.align(" ".join(text), heard, len(x) / sr); words, _ = VW.correct(words, VW.loudness(x, sr), VW.hiss(x, sr))
    book = load(WORDS, {}); old = book.get(row, {}); fix = old.get("set", {})
    for k, t in fix.items(): n, q = k.split(" ", 1); assert words[int(n)][0] == q, (k, words[int(n)]); words[int(n)][1] = t
    book[row] = dict(key=key, words=words, **({"set": fix} if fix else {}), **({"not_heard": missed} if missed else {})); tmp = str(WORDS) + ".tmp"
    Path(tmp).write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(book.items())) + "\n}\n"); os.replace(tmp, WORDS)
    print(f"{row}: {len(words)} words, {len(x) / sr:.2f} s" + (f", NOT HEARD, set by hand: {missed}" if missed else "")); return book[row]


def plan(row, shot=None, real=None):
    f, key = recording(row, real); b = load(WORDS, {}).get(row)
    if not b or b["key"] != key: b = listen(row, real)
    pages, _ = said(row); s = {k: v for k, v in load(HERE / "voice_rows.json", {})[row].items() if k not in ("pages", "shots")}; s.update(load(HERE / "voice_rows.json", {})[row].get("shots", {}).get(shot, {}))
    o = VP.plan(dict(s, pages=pages, words=[q[:2] for q in b["words"]]), str(f)); o["lines"] = [[g, h, [[w.replace("'", "’"), t] for w, t in L]] for g, h, L in o["lines"]]; return o


def page(args, pl):
    env = {**os.environ, "NODE_PATH": os.pathsep.join(q for q in (os.environ.get("NODE_PATH"), "/usr/local/lib/node_modules_global", "/opt/node22/lib/node_modules", "/usr/local/lib/node_modules_global/lib/node_modules") if q)}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t: json.dump(pl, t)
    try: subprocess.run(["node", str(HERE / "page_render.js"), str(HERE / "voice.html"), *args, "--plan", t.name], check=True, env=env)
    finally: os.unlink(t.name)


def layer(row, at, frames, out, shot=None, real=None):
    """The transparent layer of one shot; kept if nothing of it has changed. Returns its path."""
    pl = plan(row, shot, real); out = Path(out); key = json.dumps([pl, round(at, 4), frames, (HERE / "voice.html").stat().st_mtime], sort_keys=True); k = out.with_suffix(".key")
    if out.exists() and k.exists() and k.read_text() == key: return out
    out.parent.mkdir(parents=True, exist_ok=True); t0 = VP.PRE - at; tmp = out.with_suffix(".part.mov"); page(["seq", "card", f"{t0:.5f}", f"{t0 + frames / FPS:.5f}", str(tmp)], pl); os.replace(tmp, out); k.write_text(key); return out


if __name__ == "__main__":
    a = sys.argv[1:]; opt = {}
    for k in [q for q in a if q.startswith("--")]: i = a.index(k); opt[k[2:]] = a[i + 1]; del a[i:i + 2]
    real = json.loads(Path(opt["real"]).read_text()) if "real" in opt else None
    if a[0] == "listen": [listen(r, real) for r in a[1:]]
    elif a[0] == "layer": print(layer(a[1], float(a[2]), int(a[3]), a[4], opt.get("shot"), real))
    else: page(["still", "card", str(VP.PRE + float(a[2])), a[3]], plan(a[1], opt.get("shot"), real))
