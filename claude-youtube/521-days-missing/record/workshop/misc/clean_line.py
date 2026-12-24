"""clean_line.py FILE LINE [apply 'new words']: shows a line with the private words masked; with apply, puts neutral words in their place. The words are never printed."""
import contextlib, io, re, runpy, sys
S = "$WORK"
a = sys.argv[1:]; sys.argv = [S + "/agents/facts/private_words.py"]
with contextlib.redirect_stdout(io.StringIO()): kinds = runpy.run_path(S + "/agents/facts/private_words.py")["kinds"]
L = open(a[0], encoding="utf8").read().split("\n"); n = int(a[1]) - 1; l = L[n]
for k, w in kinds.items():
    pat = re.compile(r"\b" + re.escape(w).replace(r"\ ", r"[\s_-]*") + r"\b", re.I)
    if len(a) > 3 and a[2] == "apply": l = pat.sub(a[3], l)
    else: l = pat.sub("<" + k + ">", l)
print(l[:600])
if len(a) > 3 and a[2] == "apply": L[n] = l; open(a[0], "w", encoding="utf8").write("\n".join(L))
