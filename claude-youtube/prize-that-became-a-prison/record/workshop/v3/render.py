import re, sys, importlib.util
ROWS_PATH, OUT_PATH = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], ROWS_PATH]
spec = importlib.util.spec_from_file_location("timing", sys.argv[0].replace("render.py", "timing.py"))
tm = importlib.util.module_from_spec(spec); spec.loader.exec_module(tm)
m, chap, words = tm.m, tm.chap, tm.words
ROWS = m.R
BY = {r["id"]: r for r in ROWS}
TOTAL = ROWS[-1]["end"]

def mmss(s):  # prose time
    s = int(s + 0.0001)
    return f"{s//60}:{s%60:02d}"
def mmssd(s):
    return f"{int(s//60)}:{s%60:04.1f}"

def word_time(rid, word):
    r = BY[rid]
    toks = re.findall(r"[A-Za-z0-9']+(?:[-'][A-Za-z0-9]+)*", r["text"].replace("—", " "))
    i = [t.strip("'").lower() for t in toks].index(word.lower())
    before = sum(2 if re.fullmatch(r"(19|20)\d\d", t) else 1 for t in toks[:i])
    rate = r.get("rate") or (m.VO_RATE[r["ch"]] if r["kind"] == "vo" else (m.TIM24 if r["year"] == 2024 else m.TIM26))
    return r["start"] + before / rate * 60

def fill(text):
    text = re.sub(r"\{w:(\w+):([\w']+)\}", lambda g: mmss(word_time(g.group(1), g.group(2))), text)
    text = re.sub(r"\{(c\d\d_\w+)\}", lambda g: mmss(BY[g.group(1)]["start"]), text)
    text = re.sub(r"\{end:(\d\d)\}", lambda g: mmss(chap[g.group(1)]["end"]), text)
    text = re.sub(r"\{start:(\d\d)\}", lambda g: mmss(chap[g.group(1)]["start"]), text)
    text = text.replace("{TOTAL}", mmss(TOTAL))
    return text

def esc(s):
    return s.replace("|", "\\|")

def row_md(r):
    t = mmssd(r["start"]) if r["ch"] == "00" else mmss(r["start"])
    if r["kind"] == "vo":
        narr = esc(r["text"])
        arch = esc(r["arch"]) if r["arch"] else "—"
    elif r["kind"] == "tim":
        narr = "*(Tim Hunt's real voice)*"
        when = m.V01 if r["year"] == 2024 else m.V03
        written = "spoken; GPO transcript" if r["year"] == 2024 else "S2 is his written text, delivered in person"
        parts = [f"**\"{esc(r['text'])}\"** Tim Hunt, {when}; {r['src']} ({written})."]
        if r.get("note"): parts.append(esc(r["note"]).rstrip(".") + ".")
        if r.get("held"):
            parts.append(r.get("heldtext") or "Held: the sentence stops one word short; after 1.2 s of digital silence the next shot opens on its next syllable.")
            if not parts[-1].endswith("."): parts[-1] += "."
        arch = " ".join(parts)
    else:
        narr = f"*{esc(r['text'])}* ({r['secs']:.1f} s)"
        arch = "—"
    return f"| {t} | {narr} | {esc(r['pic'])} | {arch} | {esc(r['snd']) or ' '} |"

TOP = open(sys.argv[0].replace("render.py", "top.md")).read()
BOTTOM = open(sys.argv[0].replace("render.py", "bottom.md")).read()
CHAPNOTES = {}
cur = None
for line in open(sys.argv[0].replace("render.py", "chapters.md")).read().splitlines():
    mm = re.match(r"^@@(\d\d)$", line)
    if mm: cur = mm.group(1); CHAPNOTES[cur] = []; continue
    if cur: CHAPNOTES[cur].append(line)

out = [fill(TOP)]
for k, (title, sub) in m.CH.items():
    c = chap[k]
    length = c["end"] - c["start"]
    rate = m.VO_RATE[k]
    head = f"## {k} · {title} ({mmss(c['start'])}–{mmss(c['end'])}, about {round(length)} s)"
    out.append(head)
    out.append("")
    out.append(f"*Estimated length {round(length)} s: narrator {c['vo_w']} words at {rate} words a minute ({c['vo_s']:.0f} s), Tim's real voice {c['tim_s']:.0f} s, holds and silences {c['hold_s']:.0f} s, breaths between lines.*")
    out.append("")
    notes = "\n".join(CHAPNOTES.get(k, [])).strip()
    if notes:
        out.append(fill(notes)); out.append("")
    out.append("| Time | Narration (verbatim) | Picture and story type | Real archival media | Sound |")
    out.append("| --- | --- | --- | --- | --- |")
    for r in ROWS:
        if r["ch"] == k: out.append(row_md(r))
    out.append("")
    out.append("---")
    out.append("")
out.append(fill(BOTTOM))
open(OUT_PATH, "w").write("\n".join(out))
print("written", OUT_PATH, mmss(TOTAL))
