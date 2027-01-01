#!/usr/bin/env python3
"""Read a script written as Markdown tables (| id | Spoken | Seen | Light | Sec |) into one list of rows.

    python3 script/tools/treatment.py script/treatments/c_fiction.md            -> counts
    python3 script/tools/treatment.py script/treatments/c_fiction.md --heard    -> only what is heard, as a reader would meet it
    python3 script/tools/treatment.py script/treatments/c_fiction.md --json out.json

A row's kind: n = narrator, v = a real person's voice, b = a breath or the title, nobody speaks.
"""
import json
import re
import sys

WORD = re.compile(r"[A-Za-zÀ-ž0-9’']+")


def rows(path):
    out, chapter = [], None
    for line in open(path, encoding="utf8"):
        h = re.match(r"^#{2,4}\s+(?:Chapter\s+)?(\d{1,2})[.:)]?\s+(.+?)\s*$", line)
        if h:
            chapter = (int(h.group(1)), h.group(2))
            continue
        c = [x.strip() for x in line.strip().strip("|").split(" | ")] if line.startswith("|") else []
        if len(c) < 3 or not re.match(r"^\**[0-9]{1,2}[.\-][0-9]{1,2}[a-z]?\**$", c[0]):
            continue
        said, notes = c[1], re.findall(r"\[CHECK[^\]]*\]", c[1])
        said = re.sub(r"\s*\[CHECK[^\]]*\]", "", said).strip()
        real = re.search(r"\[REAL VOICE:\s*((?:[^\[\]]|\[[^\]]*\])+)\]", said)
        if real:
            body = real.group(1)
            words = re.search(r"“(.+)”", body)
            row = dict(kind="v", who=re.split(r",\s*“|:\s*“", body)[0].strip(), say=words.group(1) if words else body)
        elif said.startswith("(") or not said:
            row = dict(kind="b", say=said.strip("()"))
        else:
            row = dict(kind="n", say=said)
        sec = re.search(r"[\d.]+", c[-1])
        row.update(id=c[0].strip("*"), chapter=chapter, pic=c[2], light=c[3] if len(c) > 4 else "", sec=float(sec.group()) if sec else 0.0, check=notes)
        out.append(row)
    return out


def words(s):
    return len(WORD.findall(s))


if __name__ == "__main__":
    R = rows(sys.argv[1])
    if "--json" in sys.argv:
        json.dump(R, open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
    elif "--heard" in sys.argv:
        ch = None
        for r in R:
            if r["chapter"] != ch:
                ch = r["chapter"]
                print(f"\n\n[chapter {ch[0]}: {ch[1]}]\n" if ch else "")
            print(r["say"] if r["kind"] == "n" else f"\n    {r['who']}, real voice: “{r['say']}”\n" if r["kind"] == "v" else f"\n    ({r['say']})\n")
    else:
        n = sum(words(r["say"]) for r in R if r["kind"] == "n")
        v = sum(words(r["say"]) for r in R if r["kind"] == "v")
        t = sum(r["sec"] for r in R)
        print(f"{len(R)} rows, narrator {n} words, real voices {v} words, {int(t // 60)}:{int(t % 60):02d}, {sum(len(r['check']) for r in R)} checks")
