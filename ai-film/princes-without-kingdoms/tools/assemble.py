#!/usr/bin/env python3
"""Cut the five takes into the 25 shots in film order: 2:00, 2,880 frames, 2520x1080, 24 fps.
Each shot is taken from the start of its window in its take (plus a few frames where the window has room,
so no frame of the shot before leaks across Kling's cut), scaled to 2520 wide and centre-cropped to 1080.
Each take's sound comes from out/takes_audio/<TAKE>.wav (tools/clean_takes.py: whines notched, hiss reduced, Korvenia's
recordings moved off her lips, hums in tune, a little room); the takes with voices are levelled to -24 LUFS, the voiceless
KWIND-15 tower take gets a fixed +6 dB (levelling it lifted its drone by 10 dB). Missing takes become black and silent.
    python3 tools/assemble.py out/edit"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=lambda *a: os.path.join(HERE,*a)
OUT=P(sys.argv[1] if len(sys.argv)>1 else 'out/edit'); os.makedirs(OUT,exist_ok=True)
TAKES={'KW1':'out/takes/KW1_1080.mp4','KW2':'out/takes/KW2.mp4','KO1':'out/takes/KO1.mp4','SO1':'out/takes/SO1.mp4','AE1':'out/takes/AE1.mp4'}
# shot, film start frame, film length (frames), take, window start (s), window end (s)
SHOTS=[('01',0,120,'KW1',0.0,5.5),('02',120,120,'KO1',0.0,5.5),('03',240,90,'SO1',0.0,4.25),('04',330,150,'AE1',0.0,6.75),
('05',480,90,'KO1',5.5,9.75),('06',570,150,'SO1',4.25,11.0),('07',720,120,'SO1',11.0,16.25),('08',840,120,'AE1',6.75,12.0),
('09',960,120,'KW1',5.5,11.0),('10',1080,120,'KW1',11.0,16.5),('11',1200,120,'KO1',9.75,15.0),('12',1320,120,'SO1',16.25,21.5),
('13',1440,120,'AE1',12.0,17.25),('14',1560,60,'KO1',15.0,17.75),('15',1620,30,'SO1',21.5,23.0),('16',1650,30,'AE1',17.25,18.75),
('17',1680,120,'KO1',18.0,23.0),('18',1800,37,'SO1',23.042,24.584),('19',1837,63,'AE1',18.875,21.5),('20',1900,140,'AE1',21.583,27.417),
('21',2040,120,'SO1',26.0,33.0),('22',2160,120,'KW1',16.5,22.0),('23',2280,120,'KW1',22.0,27.5),('24',2400,120,'KW1',27.5,33.0),('25',2520,360,'KW2',1.5,17.0)]
assert SHOTS[-1][1]+SHOTS[-1][2]==2880 and all(SHOTS[i][1]+SHOTS[i][2]==SHOTS[i+1][1] for i in range(24))
def run(c): return subprocess.run(c,capture_output=True,text=True)
def lufs(f):
    r=run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128','-f','null','-'])
    for l in r.stderr.splitlines()[::-1]:
        if l.strip().startswith('I:'): return float(l.split()[1])
# shots 17-20 re-timed: her hum completes (17), the Actor's blur and whip are left out (18), "Eren" is not clipped (20)
AUD=lambda k: P('out/takes_audio',k+'.wav')
lev={'KW1':6.0}
for k in TAKES:
    if k not in lev and os.path.exists(AUD(k)):
        L=lufs(AUD(k)); lev[k]=round(-24.0-L,2) if L and L>-70 else 0.0
print('take gains (dB):',lev)
def cut(s):
    n,st,fr,tk,a,b=s; o=os.path.join(OUT,f's{n}.mp4'); L=fr/24.0
    src=P(TAKES[tk])
    VF='scale=2532:-2:flags=lanczos,crop=2520:1080,setsar=1,fps=24,format=yuv420p'
    if not os.path.exists(src):
        c=['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=black:s=2520x1080:r=24','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-frames:v',str(fr),'-t',f'{L:.4f}']
    else:
        slack=(b-a)-L; off=min(3/24.0,max(0.0,slack)) if a>0 else 0.0
        c=['ffmpeg','-v','error','-y','-ss',f'{a+off:.4f}','-i',src,'-ss',f'{a+off:.4f}','-i',AUD(tk),'-map','0:v','-map','1:a','-frames:v',str(fr),'-vf',VF,'-af',f'volume={lev.get(tk,0)}dB,aresample=48000,apad','-t',f'{L:.4f}','-ar','48000','-ac','2']
    c+=['-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','pcm_s16le',o.replace('.mp4','.mov')]
    r=run(c); return n,r.returncode,r.stderr[-300:]
with ThreadPoolExecutor(6) as ex:
    for n,rc,err in ex.map(cut,SHOTS):
        if rc: print('shot',n,'FAILED',err)
lst=os.path.join(OUT,'list.txt'); open(lst,'w').write(''.join(f"file 's{s[0]}.mov'\n" for s in SHOTS))
r=run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-c','copy',os.path.join(OUT,'cut_dialog.mov')]); print('concat',r.returncode,r.stderr[-300:])
r=run(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames,width,height','-of','csv=p=0',os.path.join(OUT,'cut_dialog.mov')]); print('cut:',r.stdout.strip())
