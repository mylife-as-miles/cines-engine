#!/usr/bin/env python3
"""TWELVE: put the six 30-second takes into one page for the author: for each take the references to attach, in
order, and its AUTEUR VIDEO PROMPT.

    python tools/six_takes_md.py        (run from ai-film/twelve)

Reads prompts/seq/S1.md to S6.md, writes out/handover/TWELVE_six_takes_30s.md and each prompt alone as
out/handover/TWELVE_take_N.txt. It also makes sure each prompt's MOVIE COLOR opens with the sentence on how Prisoners
is photographed (design/BIBLE.md, "The look", point 5), the same words in all six.
"""
import os, re

LOOK = ("Photographed as Prisoners is: muted and desaturated, colour only where a real lamp puts it; one source at a "
        "time, so a face is lit from one side and falls into shadow on the other; night nearly black and read by a single light. ")
DRIVE = "https://drive.google.com/drive/folders/1lIwub0V_jAucUVfEM2Rw6YWdwxXBOlLn"


def take(n):
    path = "prompts/seq/S%d.md" % n
    s = open(path).read()
    m = re.search(r"```text\n(.*?)\n```", s, re.S)
    block = m.group(1)
    if LOOK.strip() not in block:
        block2 = block.replace("## MOVIE COLOR\n", "## MOVIE COLOR\n" + LOOK, 1)
        assert block2 != block, "no MOVIE COLOR in S%d" % n
        s = s.replace(block, block2); block = block2
        open(path, "w").write(s)
    title = s.splitlines()[0].lstrip("# ").strip()
    film = re.search(r"^Film time[^\n]*", s, re.M).group(0)
    attach = re.search(r"^Attach, in this order:[^\n]*", s, re.M).group(0)
    files = re.findall(r"`refs/([^`]+)`", attach)
    edit = re.search(r"## In the edit\n(.*?)(?=\n## |\Z)", s, re.S)
    return dict(n=n, title=title, film=film, attach=attach, files=files, block=block, edit=(edit.group(1).strip() if edit else ""))


def main():
    T = [take(n) for n in range(1, 7)]
    os.makedirs("out/handover", exist_ok=True)
    out = ["# TWELVE — six takes of 30 seconds: the references and the prompts", "",
           "The whole film as six generations of exactly 30 seconds, each one unbroken shot, cut where the screenplay gives a place to hide a join: a white flash, a dark coat, a tree trunk, his coat, the house wall. Each take is written in the AUTEUR VIDEO PROMPT, every section, with plain @Image references.", "",
           "Every image named below is in the Drive folder: " + DRIVE, "",
           "Settings for every take: Seedance 2.5 · Draft · 21:9 · 30 s · sound on. Attach the images in the order given (that order is the @Image numbering), then paste the whole prompt.", "",
           "Every voice is spoken or sung in the take, from the voice bible: nothing is laid in afterwards except the titles.", "",
           "| Take | Film time | What it holds | Begins | Ends | Images |", "| --- | --- | --- | --- | --- | --- |"]
    holds = {1: ("The corridor, his face; the open door, I to IV; the street doors, the ring", "his face", "pure white"),
             2: ("The steps, the question, his silence; the families, the Mother, the shove", "pure white", "a dark coat"),
             3: ("The rope; Daniel, the phone; the corner; the street", "a dark coat", "a tree trunk"),
             4: ("The street, her voice through the phone; the gate, the box, the V", "a tree trunk", "his coat"),
             5: ("His face as he understands; the garden; the window", "his coat", "the house wall"),
             6: ("Back to the gate; what lies in the snow; the glove; five rings", "the house wall", "the five rings, then black")}
    for t in T:
        h = holds[t["n"]]
        out.append("| %d | %s | %s | %s | %s | %d |" % (t["n"], t["film"].replace("Film time ", "").split(" · ")[0], h[0], h[1], h[2], len(t["files"])))
    out += ["", "The takes add up to 3 minutes of picture. The screenplay runs about 2 minutes 55 with its black at the head and the tail, so there is room to trim inside each join.", ""]
    for t in T:
        out += ["---", "", "## TAKE %d — %s" % (t["n"], t["title"].split("·", 1)[-1].strip() if "·" in t["title"] else t["title"]), "", t["film"], "",
                "**References to attach, in this order:**", ""]
        out += ["%d. `%s`" % (i + 1, f) for i, f in enumerate(t["files"])]
        out += ["", "**The prompt:**", "", "```text", t["block"], "```", ""]
        if t["edit"]:
            out += ["**In the edit:**", "", t["edit"], ""]
        open("out/handover/TWELVE_take_%d.txt" % t["n"], "w").write(t["block"] + "\n")
    open("out/handover/TWELVE_six_takes_30s.md", "w").write("\n".join(out))
    for t in T:
        print("take %d: %5d characters, %d images: %s" % (t["n"], len(t["block"]), len(t["files"]), ", ".join(t["files"])))


if __name__ == "__main__":
    main()
