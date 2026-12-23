"""Second set of real voices, cut from the two full station reports (d = KOAA, e = KUTV, container time):
CLIPS=<folder> python cut_set2.py OUTDIR NAME ...    film time <- source time, whole film frames, level and tone fitted to the narrator's takes"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain; from chain import *
chain.OUT=sys.argv[1]; WANT=sys.argv[2:]        # names: 08_04r 08_02r 06_04r 08_01r 06_05v
_c={}
SRC=os.environ.get('CLIPS') or sys.exit('set CLIPS to the folder that holds a.mp4 b.mp4 d.mp4 e.mp4 h.mp4 (not kept in the repository)')
def src(f):
    """mono sound of f.mp4 with the file's own time as zero (KUTV's sound starts 14 ms after the file: that gap is filled with silence)"""
    if f not in _c:
        p=subprocess.run(['ffmpeg','-v','error','-i',f'{SRC}/{f}.mp4','-map','0:a:0','-af','aresample=48000:async=1:first_pts=0:resampler=soxr:precision=28,pan=mono|c0=0.5*c0+0.5*c1','-f','f32le','-'],capture_output=True,check=True).stdout
        _c[f]=np.frombuffer(p,np.float32).astype(np.float64)
    return _c[f]

def t08_04r():
    """the other player at the kitchen table. 'situation' ends at 125.51 (the brief's 125.325 is inside its 'sh'), 'And' follows at once:
    so 4 film frames come out of the middle of his breath before 'to get her out' (film 4.99 s); the picture there has no lips"""
    D=tone(src('d'),[]); n=177*2000; x=np.zeros(n); s0=117.975
    lay(x,D,s0,122.970,s0,.004,.040)                                   # I am so proud of how brave she was to trust me and my mom
    lay(x,D,122.930+4*F,s0+4*F+n/FS,s0+4*F,.040,.030)                  # to get her out of that horrible situation.
    finish('08_04r',x,177,target=TARGET-.1,fade_out=.004,ratio=.75,lim=4.5)
def t08_02r():
    """the other player's mother in her kitchen, one unbroken sentence. In sync with the picture: starts exactly at KOAA 103.06.
    This copy is 2-3 dB darker above 2.5 kHz than the NBC one, so it gets that much more treble"""
    D=tone(src('d'),[peak(760,-1.5,1.0),peak(3000,3.0,.8),shelf(5000,2.5),shelf(7000,3.0)]); n=190*2000; x=np.zeros(n)
    lay(x,D,103.066,103.06+n/FS,103.06,.010,.024)
    finish('08_02r',x,190,target=TARGET-.1,fade_out=.004,ratio=.7,lim=3.5)
def cut(f,g,bw): return peak(f,g,f/bw)                             # narrow cut: centre, dB, width in Hz
def hp(f): return butter(4,f,'hp',fs=FS,output='sos')
# KUTV lays a quiet music bed under both people (E major / C sharp minor, 25-35 dB below the voices): narrow cuts on its steady notes,
# about 10 Hz wide, so a voice only passes through them
BED=[cut(494.5,-8.0,8.0),cut(659.8,-10.0,9.0),cut(831.0,-10.0,10.0),cut(989.5,-10.0,12.0),cut(1321.5,-10.0,14.0)]
def t06_04r():
    """the other player on the webcam: a hole near 800 Hz, too much at 2 kHz and at 400 Hz, little above 4 kHz against his kitchen takes.
    No lips in the picture: starts 23 ms later than 74.06, so the soft end of 'everything' keeps 23 ms more"""
    EQ=[peak(420,-3.5,1.3),peak(800,9.0,2.2),peak(1580,5.0,2.2),peak(2060,-4.5,2.6),peak(3000,2.0,1.2),shelf(4300,4.5)]
    E=sosfilt(np.vstack([hp(100),cut(277.0,-14.0,9.0)]+BED+EQ),src('e')); n=126*2000; x=np.zeros(n); s0=74.083
    lay(x,E,s0+.002,s0+n/FS,s0,.008,.032)
    finish('06_04r',x,126,target=TARGET-.2,fade_out=.004,ratio=.9,lim=5.0)
def mother(name,s0,frames,fi,fo,first=.002,**k):
    """the other player's mother on the webcam; the bed's low notes (87-123 Hz) lie under her voice: high-pass at 130 Hz"""
    EQ=[peak(460,-5.0,1.3),peak(800,8.0,2.0),peak(3150,6.5,1.6),shelf(4800,3.0)]
    E=sosfilt(np.vstack([hp(130)]+BED+[cut(246.5,-6.0,6.0)]+EQ),src('e')); n=frames*2000; x=np.zeros(n)
    lay(x,E,s0+first,s0+n/FS,s0,fi,fo); finish(name,x,frames,target=TARGET-.1,fade_out=.004,ratio=.7,lim=3.5)
def t08_01r():
    """in sync with the picture: starts exactly at KUTV 170.16; ends inside the closed 't' of 'that', before 'She' (175.695)"""
    mother('08_01r',170.16,132,.012,.020)
def t06_05v():
    """OPTIONAL, not wired in. In sync with the picture: starts at KUTV 130.41667 (two frames before 130.50), because the 'Sh' of 'She' runs
    from 130.433; the word before it ends at 130.43. Ends at 138.125, after the 'f' of 'safe'. 185 frames, no edit inside"""
    mother('06_05v',130.5-2*F,185,.012,.024,first=.0185)
if __name__=='__main__':
    for w in WANT: globals()['t'+w]()
