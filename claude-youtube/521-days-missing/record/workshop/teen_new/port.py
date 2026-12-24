import re, sys
from pathlib import Path
S = Path("$WORK")
B = Path("/home/user/cines-engine/claude-youtube/521-days-missing/tools/build")
def sub(t, a, b, n=1):
    assert t.count(a) == n, (a, t.count(a)); return t.replace(a, b)
W = S / "agents/voices/work"
for name in ("lib.py", "meas.py"):
    (B / "voices" / name).write_text((W / name).read_text())
ROOTLINE = "from pathlib import Path\nR=str(Path(__file__).resolve().parents[3]/'audio/vo/scratch/v2')"
CL = "os.environ.get('CLIPS') or sys.exit('set CLIPS to the folder that holds a.mp4 b.mp4 d.mp4 e.mp4 h.mp4 (not kept in the repository)')"
c = (W / "chain.py").read_text()
c = sub(c, "R='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/v2'", ROOTLINE)
c = sub(c, '"""the chain shared by build.py and build2.py"""', '"""the chain shared by the cut_set*.py scripts"""')
(B / "voices/chain.py").write_text(c)

t = (W / "build.py").read_text()
t = sub(t, "cut from the author's two news clips: python -I build.py [OUTDIR]", "cut from the author's two news clips: CLIPS=<folder> python cut_set1.py [OUTDIR]")
t = sub(t, "R='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/v2'", ROOTLINE)
t = re.sub(r"IN='[^']*'; a=load", "IN=" + CL + "; a=load", t); assert "scratchpad" not in t
(B / "voices/cut_set1.py").write_text(t)

t = (W / "build2.py").read_text()
t = sub(t, "python build2.py OUTDIR NAME ...", "CLIPS=<folder> python cut_set2.py OUTDIR NAME ...")
t = sub(t, "chain.OUT=sys.argv[1]; WANT=sys.argv[2:]", "chain.OUT=sys.argv[1]; WANT=sys.argv[2:]        # names: 08_04r 08_02r 06_04r 08_01r 06_05v")
t = sub(t, "SRC=W.split('/agents/')[0]+'/footage/in2'", "SRC=" + CL)
t = sub(t, "for w in WANT: globals()['t'+w]()", "if __name__=='__main__':\n    for w in WANT: globals()['t'+w]()")
(B / "voices/cut_set2.py").write_text(t)

t = (S / "title/voices/build3.py").read_text()
head = '"""Third set of real voices (KUTV report, container time): CLIPS=<folder> python cut_set3.py OUTDIR 01_01r 09_03r 08_03r"""\nimport sys\nfrom cut_set2 import *\nfrom cut_set2 import src\n'
body = t[t.index("def t01_01r():"):]
body = body.replace('ns["src"]("e")', 'src("e")'); assert 'ns[' not in body
body = body.replace("for w in sys.argv[2:]: globals()[\"t\"+w]()", "if __name__ == \"__main__\":\n    for w in sys.argv[2:]: globals()[\"t\"+w]()")
(B / "voices/cut_set3.py").write_text(head + body)

t = (S / "title/voices/build4.py").read_text()
head = '"""06_05vr: the other player\'s mother, KSL (h.mp4, container time): two whole passages in their order; CLIPS=<folder> python cut_set4.py OUTDIR"""\nimport sys\nfrom cut_set2 import *\nfrom cut_set2 import src\n'
body = t[t.index("H=sosfilt("):]
body = sub(body, "H=sosfilt(np.vstack([hp(100)]+EQS[sys.argv[2]]),ns[\"src\"](\"h\"))", "H=sosfilt(np.vstack([hp(100)]),src(\"h\"))")
(B / "voices/cut_set4.py").write_text(head + body)
