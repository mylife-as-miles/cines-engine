import re, sys, json, unicodedata
def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u2014", "-").replace("\u2013", "-")
    return re.sub(r"\s+", " ", s)
def rx(ex):
    parts = re.split(r"(\{N\}|\{T\})", norm(ex))
    out = ""
    for p in parts:
        if p == "{N}": out += r"[A-Z][\w'.-]*(?: [A-Z][\w'.-]*){0,2}"
        elif p == "{T}": out += r"[A-Z][a-z]+(?: [A-Z][a-z]+)?"
        else: out += re.escape(p).replace(r"\ ", r"\s*")
    return out
data = json.load(open(sys.argv[1]))
src = {k: norm(open(v).read()) for k, v in data["files"].items()}
for card, exs in data["check"].items():
    for ex in exs:
        hit = re.search(rx(ex), src[card]) is not None
        print("OK " if hit else "MISS", card, ex[:70])
