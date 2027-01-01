"""Compare the two tunes with notated melodies: same notes in the same rhythm, in any key, at any speed.
   python -I tunes_cmp.py DIR  -> reads every .abc (also inside jsonl) and .krn below DIR
For every tune both melodies are laid on a grid of their own shortest beat; a window of the known tune is compared with phrases of ours:
  A  exact run of scale steps (diatonic intervals) from the start of a phrase
  B  share of time on which the scale step agrees, best transposition, best of several speeds (ornament-proof)"""
import json, os, re, sys, collections, pickle
import numpy as np

STEP = dict(C=0, D=1, E=2, F=3, G=4, A=5, B=6)
SEMI = [0, 2, 4, 5, 7, 9, 11]
SHARPS = "FCGDAEB"
MODE = dict(maj=0, ion=0, mix=-1, dor=-2, min=-3, aeo=-3, m=-3, phr=-4, loc=-5, lyd=1)
MAJ = {"C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7, "F": -1, "Bb": -2, "Eb": -3, "Ab": -4, "Db": -5, "Gb": -6, "Cb": -7}


def key(s):
    s = s.strip()
    k = re.match(r"([A-G][#b]?)\s*([A-Za-z]*)", s)
    acc = {}
    if k:
        mode = k.group(2).lower()[:3]
        if k.group(2) == "m" or mode.startswith("mi") and mode != "mix": mode = "min"
        n = MAJ.get(k.group(1), 0) + MODE.get(mode, 0) if k.group(1) in MAJ else 0
        for i in range(abs(max(-7, min(7, n)))):
            acc[SHARPS[i] if n > 0 else SHARPS[6 - i]] = 1 if n > 0 else -1
    for a, l in re.findall(r"([\^_=]+)([A-Ga-g])", s[k.end():] if k else s):
        acc[l.upper()] = {"^": 1, "_": -1, "=": 0, "^^": 2, "__": -2}.get(a, 0)
    return acc


TOK = re.compile(r'"[^"]*"|![^!\n]*!|\+[a-z<>().0-9]+\+|\{[^}]*\}|\[[A-Za-z]:[^\]]*\]|\[\||\|\]|::|:\||\|:|\|\|?|\[[0-9]|\((\d)(?::\d*)*|(\[)|(\])(\d*/*\d*)|([\^_=]*)([A-Ga-gzxZX])([,\']*)(\d*/*\d*)|([<>]+)|-|.', re.S)


def dur(s):
    if not s: return 1.0
    if "/" in s:
        a, b = s.split("/", 1)
        num = float(a or 1)
        sl = s.count("/")
        den = re.sub("/", "", b)
        return num / (float(den) if den else 2.0 ** sl)
    return float(s)


def abc_tune(text):
    """-> [(diatonic step, midi, length)] of the top line, in quarter notes"""
    L, acc, M = None, {}, 1.0
    body = []
    for ln in text.split("\n"):
        h = re.match(r"^([A-Za-z]):(.*)", ln)
        if h and not ln.startswith("|"):
            f, v = h.group(1), h.group(2).split("%")[0].strip()
            if f == "K" and not body: acc = key(v)
            elif f == "K": body.append(("K", v))
            elif f == "L":
                q = re.match(r"(\d+)/(\d+)", v)
                if q: L = 4 * int(q.group(1)) / int(q.group(2))
            elif f == "M":
                q = re.match(r"(\d+)/(\d+)", v)
                if q: M = int(q.group(1)) / int(q.group(2))
            continue
        if ln.startswith("%"): continue
        body.append(("B", ln.split("%")[0]))
    if L is None: L = 0.25 if M < 0.75 else 0.5
    out, bar, tup, chord, hold, nxt = [], {}, [0, 1.0], None, False, None
    for kind, ln in body:
        if kind == "K":
            acc = key(ln); continue
        for t in TOK.finditer(ln):
            s = t.group(0)
            if t.group(1):
                n = int(t.group(1)); tup = [n, {2: 1.5, 3: 2 / 3, 4: .75, 5: .4, 6: 1 / 3, 7: 2 / 7}.get(n, 1.0)]; continue
            if s.startswith("[K:"): acc = key(s[3:-1]); continue
            if s[:1] in '"!{+' and len(s) > 1: continue
            if s in ("|", "||", "|:", ":|", "::", "|]", "[|"): bar = {}; continue
            if t.group(2): chord = True; continue
            if t.group(3):
                chord = None
                if t.group(4) and out: out[-1][2] *= dur(t.group(4))
                continue
            if t.group(6):
                a, l, o, d = t.group(5), t.group(6), t.group(7), dur(t.group(8)) * L
                if tup[0]: d *= tup[1]; tup[0] -= 1
                if nxt: d *= nxt; nxt = None
                if l in "zxZX":
                    if out and chord is None: out.append([None, None, d])
                    continue
                up = l.upper(); oc = (5 if l.islower() else 4) + o.count("'") - o.count(",")
                if a: bar[(up, oc)] = {"^": 1, "_": -1, "=": 0, "^^": 2, "__": -2}.get(a, 0)
                ac = bar.get((up, oc), acc.get(up, 0))
                st, mi = STEP[up] + 7 * oc, SEMI[STEP[up]] + ac + 12 * (oc + 1)
                if chord == "in":
                    if mi > out[-1][1]: out[-1][0], out[-1][1] = st, mi
                    continue
                if chord: chord = "in"
                if hold and out and out[-1][1] == mi: out[-1][2] += d; hold = False; continue
                hold = False
                out.append([st, mi, d])
            elif t.group(9) and out:
                g = t.group(9); k = 0.5 ** len(g)
                (x, y) = (2 - k, k) if g[0] == ">" else (k, 2 - k)
                out[-1][2] *= x; nxt = y
            elif s == "-": hold = True
    return [tuple(x) for x in out]


def krn_tune(text):
    out = []
    for ln in text.split("\n"):
        s = ln.split("\t")[0]
        if not s or s[0] in "!*=.": continue
        k = re.search(r"(\d+)(\.*)", s)
        if not k: continue
        d = 4 / max(1, int(k.group(1))); d *= {0: 1, 1: 1.5, 2: 1.75}[min(2, len(k.group(2)))]
        n = re.search(r"([a-g]+|[A-G]+)([#\-n]*)", s)
        if "r" in s or not n:
            if out: out.append((None, None, d))
            continue
        l = n.group(1); oc = 3 + len(l) if l[0].islower() else 4 - len(l)
        ac = n.group(2).count("#") - n.group(2).count("-")
        up = l[0].upper(); st, mi = STEP[up] + 7 * oc, SEMI[STEP[up]] + ac + 12 * (oc + 1)
        if "]" in s or "_" in s:
            if out and out[-1][1] == mi: out[-1] = (st, mi, out[-1][2] + d); continue
        out.append((st, mi, d))
    return out


def load(root):
    db, seen = [], set()
    def put(name, src, t):
        t = [x for x in t]
        if sum(x[0] is not None for x in t) < 8: return
        h = hash(tuple((x[1], round(x[2], 3)) for x in t[:60]))
        if h in seen: return
        seen.add(h); db.append((name, src, t))
    for d, _, fs in os.walk(root):
        if "/.git" in d: continue
        for f in fs:
            p = os.path.join(d, f)
            if f.endswith(".krn"):
                s = open(p, encoding="utf-8", errors="ignore").read()
                n = re.search(r"OTL.*?: *(.*)", s); a = re.search(r"ARE: *(.*)", s)
                put((n.group(1) if n else f) + " / " + (a.group(1) if a else ""), "essen", krn_tune(s))
            elif f.endswith(".abc") or f.endswith(".abc.bak"):
                s = open(p, encoding="utf-8", errors="ignore").read()
                for tune in re.split(r"\n(?=X:)", "\n" + s):
                    if "K:" not in tune: continue
                    n = re.search(r"T: *(.*)", tune); o = re.search(r"^O: *(.*)", tune, re.M)
                    put((n.group(1).strip() if n else f) + " / " + (o.group(1).strip() if o else ""), os.path.relpath(p, root)[:40], abc_tune(tune))
            elif f.endswith(".jsonl"):
                for ln in open(p):
                    r = json.loads(ln)
                    if r["task"] not in ("cataloging", "generation", "segmentation", "harmonization"): continue
                    s = r["input"] if r["task"] == "cataloging" else r["output"]
                    n = re.search(r"T: *(.*)", r["output"] if r["task"] == "cataloging" else "")
                    try: put((n.group(1) if n else "") , "mh:" + r["dataset"], abc_tune(s))
                    except Exception: pass
    return db


if __name__ == "__main__":
    db = load(sys.argv[1]); pickle.dump(db, open(sys.argv[2], "wb"), 4)
    print(len(db), "melodies"); print(collections.Counter(d[1].split("/")[0] + "/" + (d[1].split("/")[2] if d[1].count("/") > 1 else "") for d in db).most_common(30))
