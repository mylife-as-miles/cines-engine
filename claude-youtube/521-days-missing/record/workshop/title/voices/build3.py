"""Third set of real voices (KUTV report, container time): python build3.py OUTDIR NAME ...   same chain as build2.py"""
import sys, os
S="$WORK"
sys.path.insert(0,S+"/agents/voices/work"); sys.dont_write_bytecode=True
import types
src=open(S+"/agents/voices/work/build2.py").read().rsplit("for w in WANT",1)[0].replace("os.path.dirname(os.path.abspath(__file__))",repr(S+"/agents/voices/work"))
ns={"__name__":"b2","__file__":S+"/agents/voices/work/build2.py"}; exec(compile(src,"build2","exec"),ns); globals().update({k:v for k,v in ns.items() if not k.startswith("__")})
def t01_01r():
    """the other player on the webcam, 'And then she told me how she was on the news.' No lips in the picture. 70.72 -> 73.553"""
    EQ=[peak(420,-3.5,1.3),peak(800,9.0,2.2),peak(1580,5.0,2.2),peak(2060,-4.5,2.6),peak(3000,2.0,1.2),shelf(4300,4.5)]
    E=sosfilt(np.vstack([hp(100),cut(277.0,-14.0,9.0)]+BED+EQ),ns["src"]("e")); n=68*2000; x=np.zeros(n); s0=70.72
    lay(x,E,s0+.002,s0+n/FS,s0,.012,.030); finish("01_01r",x,68,target=TARGET-.2,fade_out=.004,ratio=.9,lim=5.0)
def t09_03r():
    """his mother, webcam, in sync from 101.041667: 'I just saw ... on that.' The word before ends at 101.02; the boy begins at 105.94"""
    mother("09_03r",101.041667,116,.012,.030)
def t08_03r():
    """his mother, webcam, in sync from 190.291667: 'It was the most amazing feeling ... at life.' The reporter begins at 197.20"""
    mother("08_03r",190.291667,160,.012,.040)
for w in sys.argv[2:]: globals()["t"+w]()
