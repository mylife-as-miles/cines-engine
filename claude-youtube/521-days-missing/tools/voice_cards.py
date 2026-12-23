#!/usr/bin/env python3
"""voice_cards.py: the real people's words and the wave of their voice over the picture (page gfx/voice.html), as in the
first film. Reads when each real voice speaks and which shots lie under it from the edit list, the words and their times
from design/edit/voice_cards.json, the loudness from the recordings, and gives every such shot its layer. One clock runs
through all the shots of a passage, so the words stand still over the cuts.

  python3 tools/voice_cards.py                                      what it would do, and the checks; writes nothing
  python3 tools/voice_cards.py --json                               the layers of each shot, to standard output
  python3 tools/voice_cards.py --apply design/edit/cut_v2.json      takes the old voice layers out of the cut and puts these in;
                                                                    everything else in that file stays as it is
  python3 tools/voice_cards.py 08.01r --edl FILE ...                only these passages; another edit list

After every change of the cut: the edit list first, then this, then the edit list again (the cut file is written anew by
tools/make_cut.py, and its layers with it):
  (make_cut and) assemble.py time  ->  voice_cards.py --apply CUT  ->  assemble.py time  ->  the shots it names are filmed again

design/edit/voice_cards.json, "passages": {id: {...}}:
  pages   the words as they stand: one text a page (a sentence or a part of one), " / " between lines, *heavy* for a heavy
          line (never more than two places in a sentence, never a word about the abuse). The words must be the timing file's,
          all of them, in order. Without "pages" the lines are broken by a plain rule, with nothing heavy.
  words   [[word, start, end], ...] seconds in the recording: written by tools/voice_words.py ("set": corrections by hand)
  side    left or right; x, maxw, ya, wy, keep, scale, shade, veil, vx, vy: the page's own settings (gfx/voice.html)
  shots   {shot id: {...}} the same settings for one shot: "veil" (how dark the column is, 0..1) as each picture needs it;
          "from": 2 shows only the pages from the second on, for a shot where the words stand in another place;
          "off": true leaves a shot without words
"""
import argparse
import base64
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_words as V

ROOT = V.ROOT
EDL = ROOT / "design/edit/EDL_v2.json"
FPS, PER, PRE = 24, 48, 1.0                    # the passage's clock starts one second before its voice
LEAD, OPEN = 2 / 24, 2 / 24 + 0.26             # as in the page
MIN = 0.42                                     # the assembler drops a layer under 0.4 s
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
SETTINGS = ("side", "x", "maxw", "ya", "wy", "wn", "keep", "scale", "shade", "veil", "vx", "vy")
DEFAULT = {"left": {"side": "left", "x": 140, "maxw": 700, "veil": 0.8}, "right": {"side": "right", "x": 1080, "maxw": 700, "veil": 0.8}}


def envelope(i):
    """The recording's loudness for the wave: one letter per 1/48 s, 0 = 26 dB under its loud parts, 63 = its peaks."""
    x, sr = V.recording(i)
    n = sr / PER
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[int(k * n):int((k + 1) * n)].astype(np.float64) ** 2)) + 1e-9) for k in range(int(len(x) / n))])
    top = np.percentile(db, 99)
    a = np.clip((db - top + 26) / 26, 0, 1) ** 1.5              # steeper than the ear hears it: the syllables stand apart
    return "".join(B64[int(round(v * 63))] for v in a), len(x) / sr


WEAK = {"i", "a", "an", "the", "to", "my", "of", "and", "or", "but", "she", "he", "we", "they", "it", "you", "was", "is", "with",
        "that", "in", "on", "at", "for", "her", "his", "me", "how", "when", "because", "so", "this", "these", "those"}


def plain_pages(text, chars=24):
    """The rule for a passage without hand-made pages: a sentence a page, lines of up to `chars` letters that end at a
    comma or before a small word rather than after one, and no word alone on a line."""
    pages = []
    for s in re.findall(r"[^.?!]+[.?!]+[\"”]?|[^.?!]+$", text):
        w = s.split()
        best = [(0, [])] + [None] * len(w)
        for j in range(1, len(w) + 1):
            for i in range(j):
                n = len(" ".join(w[i:j]))
                c = max(0, n - chars) * 40 + max(0, 15 - n) * 3 + 6 + (60 if j - i == 1 and len(w) > 1 else 0)
                if j < len(w):
                    c += -14 if w[j - 1][-1] in ",;:" else 14 if w[j - 1].lower() in WEAK else 0
                if best[i] is not None and (best[j] is None or best[i][0] + c < best[j][0]):
                    best[j] = (best[i][0] + c, best[i][1] + [" ".join(w[i:j])])
        pages.append(" / ".join(best[-1][1]))
    return pages


def lines_of(i, P, text):
    """[[page, heavy, [[word, t on the passage's clock], ...]], ...] and the end of each word."""
    if not P.get("words"):
        raise SystemExit(f"{i}: no word times yet. First: python3 tools/voice_words.py {i}")
    words, k, out = P["words"], 0, []
    if [w[0] for w in words] != text.split():
        raise SystemExit(f"{i}: its words are not the timing file's any more. Again: python3 tools/voice_words.py {i}")
    pages = P.get("pages") or plain_pages(text)
    for p, page in enumerate(pages):
        for row in page.split("/"):
            row = row.strip()
            heavy = row.startswith("*") and row.endswith("*")
            ws = row.strip("*").split()
            if not ws or "*" in row.strip("*"):
                raise SystemExit(f"{i}: page {p + 1}: a line is heavy as a whole (*like this*) or not at all: {row!r}")
            for w in ws:
                if k >= len(words) or w != words[k][0]:
                    raise SystemExit(f"{i}: page {p + 1}: {w!r} stands where the recording has {words[k][0] if k < len(words) else 'nothing'!r}")
                k += 1
            out.append([p, int(heavy), [[w, round(PRE + words[k - len(ws) + q][1], 3)] for q, w in enumerate(ws)]])
    if k != len(words):
        raise SystemExit(f"{i}: the pages end before the recording does (next word: {words[k][0]!r})")
    return out


def visible(lines, a, b, keep):
    """Only the lines that stand on screen some time between a and b on the passage's clock."""
    act = [L[2][0][1] - OPEN for L in lines]
    out = []
    for n, L in enumerate(lines):
        gone = next((j for j in range(n + 1, len(lines)) if lines[j][0] != L[0]), None)
        if n + keep < len(lines) and (gone is None or n + keep < gone):
            gone = n + keep
        if act[n] < b and (gone is None or act[gone] + 0.55 > a):
            out.append(L)
    return out


def passage(i, P, v, nxt, shots):
    """[(shot, layer)], and what there is to say about it."""
    lines, (env, dur), said, warn = lines_of(i, P, v["text"]), envelope(i), [], []
    vs = v["start"]
    first, last, le = P["words"][0][1], P["words"][-1][1], P["words"][-1][2]
    stop = vs + max(last + 0.95, le + 0.45)                      # the last word stays, then all of it leaves
    if nxt is not None:
        stop = max(min(stop, nxt - 0.02), vs + last + 0.85)      # but never before the last word was read
    begin, out = vs - 0.3, []
    under = [s for s in shots if s["start"] < stop - 1e-6 and s["start"] + s["frames"] / FPS > begin + 1e-6]
    for k, s in enumerate(under):
        o = dict(P.get("shots", {}).get(s["id"], {}))
        if o.pop("off", False):
            continue
        s0, s1 = s["start"], s["start"] + s["frames"] / FPS
        a, b = max(begin, s0), min(stop, s1)
        if s1 - a < MIN and s1 < stop:                           # the voice begins just before a cut
            if vs + first + 0.06 >= s1:
                continue                                         # its first word is heard after the cut
            a = max(s0, s1 - MIN)
        if s1 - b < 0.22 or b == s1:
            b = s1
        if b - a < MIN - 1e-6:
            if k and b < s1:                                     # a tail of the passage over the next cut: too short to show
                stay = s0 - (vs + last)
                if stay < 0.5:
                    warn.append(f"{s['id']}: the last word stands only {stay:.2f} s before the cut")
                continue
            warn.append(f"{s['id']}: too short for the words ({b - a:.2f} s)")
            continue
        cfg = dict(DEFAULT[o.get("side", P.get("side", "left"))])
        cfg.update({q: P[q] for q in SETTINGS if q in P})
        frm = o.pop("from", 1)
        bad = set(o) - set(SETTINGS)
        if bad:
            raise SystemExit(f"{i}: {s['id']}: unknown setting {sorted(bad)}")
        cfg.update(o)
        cin, cout = a - vs + PRE, b - vs + PRE
        keep = cfg.get("keep", 4)
        L = visible([x for x in lines if x[0] >= frm - 1], cin, cout, keep)
        e0 = max(0, int((cin - PRE - 1.6) * PER))
        e1 = min(len(env), int((cout - PRE + 0.1) * PER) + 1)
        plan = {**cfg, "lines": L, "env": env[e0:e1], "e0": int(PRE * PER) + e0}
        lay = {"page": "voice", "mode": "card", "t0": round(a - s0, 4)}
        if b < s1:
            lay["t1"] = round(b - s0, 4)
        else:
            lay["hold"] = True
        lay["in"] = round(cin, 4)
        lay["plan"] = plan
        out.append((s, lay))
        said.append(f"   {s['id']:<11} {a - s0:5.2f} to {b - s0:5.2f} s of {s1 - s0:5.2f}{' (to the cut)' if b == s1 else ''}  {cfg['side']}, column {cfg['veil']}"
                    + (f", pages from {frm}" if frm > 1 else ""))
        other = [x for x in s.get("layers", []) if "voice.html" not in x.get("page", "") and x.get("page") != "voice"]
        if other:
            warn.append(f"{s['id']} carries other type at the same time: {[x.get('mode') for x in other]}")
        named = set(P.get("shots", {}))
    here = {s["id"] for s in under}
    for q in P.get("shots", {}):
        if q not in here:
            warn.append(f"its settings name {q}, which does not lie under this voice any more")
    for s, _ in out:
        if s["id"] not in P.get("shots", {}):
            warn.append(f"{s['id']} is new under this voice: look at it and give it its own column strength")
    warn += check(i, P, v, lines, out)
    return out, said, warn


def check(i, P, v, lines, out):
    """Is each word there when it is heard, and long enough?"""
    warn, vs, late = [], v["start"], []
    spans = [(s["start"] + l["t0"], s["start"] + l.get("t1", s["frames"] / FPS), l) for s, l in out]
    words = [(w, vs + t - PRE, L[0]) for L in lines for w, t in L[2]]
    for w, t, p in words:
        on = [max(a, t - LEAD) for a, b, l in spans if b > t - LEAD and any([w, round(t - vs + PRE, 3)] in x[2] for x in l["plan"]["lines"])]
        if not on:
            warn.append(f"'{w}' at {t:.2f} s is in no shot")
        elif min(on) - t > 0.1:
            late.append((w, min(on) - t))
    if late:
        warn.append("late: " + ", ".join(f"{w} {d:+.2f} s" for w, d in late))
    if spans:
        b, l = spans[-1][1], spans[-1][2]
        stay = b - (0.3 if "t1" in l else 0.0) - words[-1][1]
        if stay < 0.5:
            warn.append(f"its last word stands only {stay:.2f} s")
    return warn


def dump_cut(cut):
    """As tools/make_cut.py writes it, but each voice layer on one line."""
    held = []

    def mark(o):
        if isinstance(o, dict):
            if o.get("page") == "voice" and "plan" in o:
                held.append(json.dumps(o, ensure_ascii=False, separators=(",", ":")))
                return f"@@voice{len(held) - 1}@@"
            return {k: mark(x) for k, x in o.items()}
        return [mark(x) for x in o] if isinstance(o, list) else o
    t = json.dumps(mark(cut), indent=1, ensure_ascii=False, sort_keys=False) + "\n"
    return re.sub(r'"@@voice(\d+)@@"', lambda m: held[int(m.group(1))], t)


def apply(path, layers, only):
    p = Path(path)
    cut = json.load(open(p, encoding="utf8"))
    had, now = {}, {}
    ids = {s["id"] for s in cut["shots"]}
    empties = any(s.get("layers") == [] for s in cut["shots"])       # does this file write an empty list, or nothing?
    lost = [k for k in layers if k not in ids]
    if lost:
        raise SystemExit(f"{p}: the edit list has shots that are not in this cut: {lost}. First: assemble.py time")
    for s in cut["shots"]:
        old = [l for l in s.get("layers", []) if l.get("page") == "voice"]
        if old and not (only and s["id"] not in layers):
            had[s["id"]] = old
            s["layers"] = [l for l in s["layers"] if l.get("page") != "voice"]
            if not s["layers"] and not empties:
                del s["layers"]
        if s["id"] in layers:
            now[s["id"]] = layers[s["id"]]
            s.setdefault("layers", []).extend(layers[s["id"]])
    p.write_text(dump_cut(cut), encoding="utf8")
    changed = [s["id"] for s in cut["shots"] if json.dumps(had.get(s["id"])) != json.dumps(now.get(s["id"]))]
    print(f"wrote {p}: {len(now)} shots carry words now; {len(changed)} of them changed" + (":" if changed else ""))
    if changed:
        print("  " + " ".join(changed))
        print("next: assemble.py time (the edit list takes the layers over), then film these shots")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--edl", default=str(EDL))
    ap.add_argument("--timing", default=str(V.TIMING))
    ap.add_argument("--cards", default=str(V.CARDS))
    ap.add_argument("--apply", metavar="CUT")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    edl = json.load(open(a.edl, encoding="utf8"))
    cards = json.load(open(a.cards, encoding="utf8"))["passages"]
    real = {x["id"]: x for x in json.load(open(a.timing, encoding="utf8")) if x.get("real")}
    only = [V.lid(i) for i in a.ids]
    voice, layers, bad = edl["voice"], {}, 0
    for k, v in enumerate(voice):
        i = v["id"]
        if i not in real or only and i not in only:
            continue
        if i not in cards:
            print(f"{i}: NOT in {Path(a.cards).name}: no words on it. First: python3 tools/voice_words.py {i}, then its side and pages", file=sys.stderr)
            bad += 1
            continue
        v = dict(v, text=real[i]["text"])
        got, said, warn = passage(i, cards[i], v, voice[k + 1]["start"] if k + 1 < len(voice) else None, edl["shots"])
        for s, l in got:
            layers.setdefault(s["id"], []).append(l)
        log = sys.stderr if a.json else sys.stdout
        print(f"{i}  {v['start']:.2f} s, {len(cards[i]['words'])} words", *said, *[f"   LOOK: {w}" for w in warn], sep="\n", file=log)
        bad += len(warn)
    if a.json:
        print(json.dumps(layers, ensure_ascii=False, indent=1))
    if a.apply:
        apply(a.apply, layers, only)
    if bad and not a.json:
        print(f"{bad} thing(s) to look at")


if __name__ == "__main__":
    main()
