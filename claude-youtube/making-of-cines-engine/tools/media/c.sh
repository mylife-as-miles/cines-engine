#!/bin/bash
# Team member C's media for C11-C16 (The D-Word): stills, crops and clip posters into out/media/c/, and the sound data
# (loudness envelopes of real stems) written into film/mk_c.js between /*DATA*/ and /*END DATA*/.
# Run from the production folder:  bash tools/media/c.sh
# Free and local only (ffmpeg, Python with numpy and Pillow). Never shows StillsLab or FrameThrower frames.
set -e
cd "$(dirname "$0")/../.."
DW=../../ai-film/d-word
F=$DW/out/cuts/D-WORD_final_v4_old-voices.mp4      # the finished film, 1920x1080
T=$DW/out/takes
O=out/media/c
mkdir -p $O

# one frame at a time (seconds), scaled to a width
at() { ffmpeg -v error -y -ss "$2" -i "$1" -frames:v 1 -vf "scale=${4:-1280}:-2:flags=lanczos" -q:v 2 "$O/$3"; }
# one frame by its index (exact), scaled
nth() { ffmpeg -v error -y -i "$1" -vf "select=eq(n\,$2),scale=${4:-1280}:-2:flags=lanczos" -frames:v 1 -q:v 2 "$O/$3"; }

# ---- posters for the clips (what the clip shows at its first frame; the video lands on top in the final picture)
at $F 106.0  c_floor.jpg        # C11 the floor during the announcement
at $F 93.5   c_counter.jpg      # C11 SOUL INTAKE rolling down to 000
at $F 301.0  c_corner.jpg       # C11 Stan at his corner, the STAN / MANAGER plate
at $F 285.2  c_karen.jpg        # C11 Karen into the elevator on her phone
at $F 310.6  c_cal.jpg          # C11 the empty personal calendar
at $F 161.3  c_laugh.jpg        # C11 the forced laugh, Chaz and Ron frozen
at $F 350.3  c_noodles.jpg      # C11 the corridor, Stan alone, "We got noodles." (the clip starts here)
at $F 41.52  c_chatter.jpg      # C11 take 1's wordless chatter (the clip ends at src 46.08, before the next shot at 46.108)
at $F 5.72   c_pen.jpg          # C12 Stan chewing a pen in the intro (the clip starts after the wipe)
at $F 160.2  c_k5play.jpg       # C13 take 5 plays
at $F 175.45 c_fyb.jpg          # C13 "Fuck you both."
at $F 176.55 c_fyb_end.jpg      # C13 its last frame (before the cut at 176.617), held until "Copy"
at $T/../tests/T01_compare_side_by_side.mp4 0.2 c_t01.jpg 1920   # C14 raw left, cel pass right
at $T/K03_magi_wide1.mp4 0.3 c_magi1.jpg                    # C14 the paid redraws of take 3's wides
at $T/K03_magi_wide2.mp4 0.3 c_magi2.jpg
at $F 0.1    c_intro.jpg        # C15 the intro with its song
at $F 20.75  c_shout.jpg        # C15 "The D-Word!" as the title lands
at $F 143.0  c_silence.jpg      # C15 the silence: eyes closed, the clock
at $F 263.5  c_depress.jpg      # C15 "That's depressing." then cue A
at $F 112.9  c_pa.jpg           # C15 the PA shot opens on the floor looking up (picture only), continuous into L15
at $F 116.4  c_pa_l15.jpg       # C15 P3: the announcer's L15 plays with its own sound (src 116.34-120.06)
at $F 120.0  c_pa_end.jpg       # C15 P3: L15's last frame, held to "Copy this"
at $F 175.52 c_k05sting.jpg     # C15 P1: take 5's "Fuck you both.", the laugh and the sting (src 175.52-180.68)
at $F 180.64 c_k05sting_end.jpg # C15 P1: its last frame, held to "Some jokes"
at $F 274.25 c_cuea.jpg         # C15 P2: cue A's hook on solo piano (src 274.25-278.59)
at $F 436.14 c_v4end.jpg        # C16 final v4 (picture only): Karen's L61, then Stan close, running on into L62
at $F 440.45 c_l62.jpg          # C16 Stan's L62 "I don't know." with its own voice (src 440.45-441.07)
at $F 441.0  c_l62_end.jpg      # C16 its last frame, held until "Copy"
at $DW/out/cuts/D-WORD_voices_before_after.mp4 12.70 c_vnew.jpg   # C16 the new voice (v3), "Anything that needs doing?"
at $DW/out/cuts/D-WORD_voices_before_after.mp4 10.62 c_vold.jpg   # C16 the old voice (v2), the same line

# ---- stills
at $F 163.3  c_grin.jpg          # C12 the D-Word's own forced laugh (the grin held too long)
nth $T/K05_cel.mp4 96 c_k5cut2.jpg     # C12 take 5, cut 2 (Stan from the waist up at the left), 4.0 s
nth $T/K09_capcut_take1.mp4 719 c_k9last.jpg   # C12 take 9's last frame as it came back (the mark on it): it became E07
for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14; do at $T/K${i}_capcut_take1.mp4 12.0 c_th$i.jpg 640; done   # C13 the fourteen takes as they came back
k=0; for s in 1.6 4.1 6.4 8.8 12.6 16.0 19.8 23.2 25.6 28.2; do k=$((k+1)); at $T/K05_cel.mp4 $s c_k5c$(printf %02d $k).jpg 640; done   # C13 take 5's ten cuts
nth $T/K04_capcut_take1.mp4 48 c_k04a.jpg; nth $T/K04_cel_v3.mp4 48 c_k04b.jpg        # C14 Stan cheering / typing (2.0 s)
nth $T/K03_capcut_take1.mp4 432 c_k03a.jpg; nth $T/K03_cel.mp4 432 c_k03b.jpg         # double Karen, Stan-Gary mix / the redraw (18.0 s)
nth $T/K03_capcut_take1.mp4 95 c_k03ca.jpg; nth $T/K03_counter.mp4 95 c_k03cb.jpg     # the counter counting up / rolling down
nth $T/K11_capcut_take1.mp4 376 c_k11a.jpg; nth $T/K11_cel.mp4 376 c_k11b.jpg         # "Stanni" / "Stan" (15.65 s)
nth $T/K08_capcut_take1.mp4 684 c_k08a.jpg; nth $T/K08_cel_v2.mp4 684 c_k08b.jpg      # Karen dissolving / whole (frame 684)
nth $T/K10_capcut_take1.mp4 218 c_k10a.jpg; nth $T/K10_cel.mp4 218 c_k10b.jpg         # the phone: ghost thumb, 10:20 / fixed
at $F 57.5 c_st1.jpg 960; at $F 63.2 c_st2.jpg 960                                    # C16 Stan in take 1 and in take 2

# ---- crops (Pillow): the watermark corner of take 9 (mark, fill smear, un-blended), the twos, the ink pass, the faces
ffmpeg -v error -y -ss 0.55 -i $T/K09_capcut_take1.mp4 -frames:v 1 $O/_k9a.png
ffmpeg -v error -y -ss 0.55 -i $T/K09_clean.mp4 -frames:v 1 $O/_k9b.png
ffmpeg -v error -y -ss 0.55 -i $T/K09_clean_v2.mp4 -frames:v 1 $O/_k9c.png
ffmpeg -v error -y -i $T/K05_cel.mp4 -vf "select=between(n\,499\,506)" -vsync 0 $O/_tw%d.png     # four held pairs (499-500 ... 505-506)
ffmpeg -v error -y -i $T/K05_capcut_take1.mp4 -vf "select=eq(n\,500)" -frames:v 1 $O/_ink_raw.png
ffmpeg -v error -y -i $T/K05_cel.mp4 -vf "select=eq(n\,500)" -frames:v 1 $O/_ink_cel.png
python3 - "$O" "$DW" <<'EOF'
import sys
from PIL import Image
O, DW = sys.argv[1], sys.argv[2]
L = Image.LANCZOS
for a, b in [('_k9a', 'c_wm_mark'), ('_k9b', 'c_wm_fill'), ('_k9c', 'c_wm_clean')]:   # the top-left corner, 3x
    Image.open(f'{O}/{a}.png').convert('RGB').crop((0, 0, 384, 216)).resize((1152, 648), L).save(f'{O}/{b}.jpg', quality=92)
for i in range(1, 9):   # Stan's head and hand, 8 frames on twos
    Image.open(f'{O}/_tw{i}.png').convert('RGB').crop((40, 0, 440, 450)).save(f'{O}/c_tw{i}.jpg', quality=90)
for a, b in [('_ink_raw', 'c_ink_raw'), ('_ink_cel', 'c_ink_cel')]:   # the face, raw take and cel pass, 2x
    Image.open(f'{O}/{a}.png').convert('RGB').crop((130, 40, 410, 320)).resize((560, 560), L).save(f'{O}/{b}.jpg', quality=92)
faces = {'STAN': 'C01_stan_sheet', 'RON': 'C02_ron_sheet', 'CHAZ': 'C03_chaz_sheet', 'PIPER': 'C04_piper_sheet', 'KAREN': 'C05_karen_sheet', 'GARY': 'C06_gary_sheet'}
box = {'STAN': (1110, 0, 1410, 300), 'RON': (1160, 0, 1460, 300), 'CHAZ': (1130, 0, 1430, 300), 'PIPER': (1140, 0, 1440, 300), 'KAREN': (1150, 0, 1450, 300), 'GARY': (1100, 0, 1400, 300)}
for k, f in faces.items():
    Image.open(f'{DW}/refs/{f}.png').convert('RGB').crop(box[k]).resize((300, 300), L).save(f'{O}/c_face_{k.lower()}.jpg', quality=92)
EOF
# ---- round 2: the faults shown, not described: the counter's digits stepping (take 3, frames 79-103, raw counting up and the
# fix rolling down), Karen's exit (take 8, drawings 680-686, raw dissolving and the fix whole, before its cel pass), and the ink pass's lines alone
for i in 1 2 3 4 5 6 7; do n=$((75 + i * 4))
  ffmpeg -v error -y -i $T/K03_capcut_take1.mp4 -vf "select=eq(n\,$n)" -frames:v 1 $O/_cnta$i.png
  ffmpeg -v error -y -i $T/K03_counter.mp4 -vf "select=eq(n\,$n)" -frames:v 1 $O/_cntb$i.png; done
for i in 1 2 3 4; do n=$((678 + i * 2))
  ffmpeg -v error -y -i $T/K08_capcut_take1.mp4 -vf "select=eq(n\,$n)" -frames:v 1 $O/_k08r$i.png
  ffmpeg -v error -y -i $T/K08_fixed.mp4 -vf "select=eq(n\,$n)" -frames:v 1 $O/_k08f$i.png; done
python3 - "$O" <<'PY'
import sys
from PIL import Image
O = sys.argv[1]; L = Image.LANCZOS
for i in range(1, 8):   # the counter's digits (1280 x 720 frame: x 870-1070, y 160-250), 3x
    for a in 'ab': Image.open(f'{O}/_cnt{a}{i}.png').convert('RGB').crop((870, 160, 1070, 250)).resize((600, 270), L).save(f'{O}/c_cnt{a}{i}.jpg', quality=92)
for i in range(1, 5):   # Karen at the doorway (x 150-400, y 140-460), 2.2x; the fix before the cel pass (tools/fix_k08.py's K08_fixed.mp4)
    for a in 'rf': Image.open(f'{O}/_k08{a}{i}.png').convert('RGB').crop((150, 140, 400, 460)).resize((550, 704), L).save(f'{O}/c_k08{a}{i}.jpg', quality=92)
# the ink pass's lines alone: where the cel pass is drawn darker than the raw take (its re-inked lines), in one dark brown,
# over the raw take lightened
import numpy as np
raw = np.asarray(Image.open(f'{O}/c_ink_raw.jpg').convert('RGB')).astype(float); cel = np.asarray(Image.open(f'{O}/c_ink_cel.jpg').convert('RGB')).astype(float)
lr = raw.mean(2); lc = cel.mean(2); ink = (lc < 95) & (lc < lr - 4)
out = raw * 0.35 + 255 * 0.65; out[ink] = (59, 42, 34)
Image.fromarray(out.clip(0, 255).astype('uint8')).save(f'{O}/c_ink_lines.jpg', quality=92)
PY
rm -f $O/_*.png

# ---- sound data: loudness envelopes of real files (dB mapped -50..0 to 0..1, one character each, as film/vo_env.js)
python3 - "$DW" film/mk_c.js <<'EOF'
import sys, json, subprocess, re
import numpy as np
DW, JS = sys.argv[1], sys.argv[2]
SR = 16000
def load(path, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None: cmd += ['-ss', str(ss)]
    if t is not None: cmd += ['-t', str(t)]
    cmd += ['-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32)
def env(x, hz):
    h = SR // hz; n = len(x) // h
    r = np.sqrt((x[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(1)) + 1e-9
    db = np.clip((20 * np.log10(r) + 50) / 50, 0, 1)
    return ''.join(chr(48 + int(round(v * 61))) for v in db)
D = {}
# the Lyria theme as sung (57 s): the bar cut before "The D-Word!" is 20.903-22.900 (audio/theme/take1_edit.json)
D['theme'] = {'hz': 10, 'e': env(load(f'{DW}/audio/theme/D-WORD_theme_lyria_take1.mp3'), 10), 'cut': [20.903, 22.900]}
# take 5's last six seconds: Stan's voice stem, and the muted-trumpet sting placed at 28.20 s (audio/stings/placements.json)
D['k5voice'] = {'hz': 25, 't0': 24.0, 'e': env(load(f'{DW}/out/voice/K05_voice.wav', 24.0, 6.0), 25)}
D['sting'] = {'hz': 25, 'at': 28.20, 'e': env(load(f'{DW}/audio/stings/sting_muted_trumpet_cheeky_tag_Eb.wav'), 25)}
# the lonely stretch, film seconds 255-395: the dialogue stems and the takes' own sound (K08-K12 laid at their starts),
# the takes' sound after shape_bed.py (scaled by the measured gain dlg_shaped_v4 / dlg_bus_v4), and cue A from 266.29 s
A, B, HZ = 255.0, 395.0, 4
n = int((B - A) * SR)
voice = np.zeros(n, np.float32); bg = np.zeros(n, np.float32)
for k in range(8, 13):
    s = 30.0 + (k - 1) * 30.0417
    for path, dst in [(f'{DW}/out/voice/K{k:02d}_voice.wav', voice), (f'{DW}/out/voice/K{k:02d}_bg.wav', bg)]:
        x = load(path); i0 = int((s - A) * SR); j0 = max(0, -i0); i0 = max(0, i0); m = min(len(x) - j0, n - i0)
        if m > 0: dst[i0:i0 + m] += x[j0:j0 + m]
bus = load(f'{DW}/out/cuts/parts/dlg_bus_v4.wav', A, B - A); shp = load(f'{DW}/out/cuts/parts/dlg_shaped_v4.wav', A, B - A)
h = SR // HZ; m = min(len(bus), len(shp), n) // h
rb = np.sqrt((bus[:m * h].reshape(m, h) ** 2).mean(1)) + 1e-7; rs = np.sqrt((shp[:m * h].reshape(m, h) ** 2).mean(1)) + 1e-7
gain = np.clip(rs / rb, 0, 1.2); bg_after = bg[:m * h].reshape(m, h) * gain[:, None]
cue = load(f'{DW}/audio/score/cueA_somewhere-to-be.wav'); music = np.zeros(n, np.float32); i0 = int((266.29 - A) * SR); mm = min(len(cue), n - i0); music[i0:i0 + mm] = cue[:mm]
D['lonely'] = {'hz': HZ, 't0': A, 't1': B, 'voice': env(voice, HZ), 'bg': env(bg, HZ), 'bgAfter': env(bg_after.reshape(-1), HZ), 'music': env(music, HZ),
               'lines': [[285.2, 287.4], [324.3, 326.4], [350.2, 359.0]], 'lonely': [266.4, 390.5], 'cueA': 266.29}   # tools/shape_bed.py's windows
# two Stan lines from different takes (edit/voice/LINES.md): L05 take 1 26.23-29.66, L07 take 2 2.72-4.33
D['stan1'] = {'hz': 25, 'e': env(load(f'{DW}/out/voice/K01_voice.wav', 26.13, 3.63), 25)}
D['stan2'] = {'hz': 25, 'e': env(load(f'{DW}/out/voice/K02_voice.wav', 2.62, 1.81), 25)}
# the seven reference voices
D['refs'] = {k: env(load(f'{DW}/audio/voices/ref_{k}.wav'), 25) for k in ['STAN', 'KAREN', 'CHAZ', 'RON', 'PIPER', 'GARY', 'ANNOUNCER']}
# take 5's sound, and its two stems (voice, background) from the separation
D['k5'] = {'hz': 20, 'take': env(load(f'{DW}/out/takes/K05_capcut_take1.mp4'), 20), 'voice': env(load(f'{DW}/out/voice/K05_voice.wav'), 20), 'bg': env(load(f'{DW}/out/voice/K05_bg.wav'), 20)}
# the announcer's line in take 3 (L15, 26.38-29.91 s: the line C15 plays in its third pause) before and after tools/pa_voice.py:
# mean spectrum in 24 log bands, 60 Hz-7.9 kHz (dB, 0 = the loudest band); and L15's loudness in the final film (src 116.34-120.06, 25 Hz)
def spec(path):
    x = load(path, 26.38, 3.53); n = 2048; w = np.hanning(n); S = np.zeros(n // 2 + 1)
    for i in range(0, len(x) - n, n // 2): S += np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR); edges = np.geomspace(60, 7900, 25); out = []
    for a, b in zip(edges[:-1], edges[1:]): m = (f >= a) & (f < b); out.append(10 * np.log10(S[m].mean() + 1e-12))
    out = np.array(out); return [round(float(v), 1) for v in out - out.max()], [round(float(e)) for e in edges]
pb, edges = spec(f'{DW}/out/takes/K03_cel_before-pa.mp4'); pa, _ = spec(f'{DW}/out/takes/K03_cel.mp4')
D['pa'] = {'edges': edges, 'before': pb, 'after': pa, 'hz': 25, 'l15': env(load(f'{DW}/out/cuts/D-WORD_final_v4_old-voices.mp4', 116.34, 3.72), 25)}
src = open(JS).read()
blob = json.dumps(D, separators=(',', ':'))
new = re.sub(r'/\*DATA\*/.*?/\*END DATA\*/', lambda _: '/*DATA*/' + blob + '/*END DATA*/', src, flags=re.S)
if new == src and '/*DATA*/' not in src: raise SystemExit('no /*DATA*/ marker in ' + JS)
open(JS, 'w').write(new)
print('data written:', len(blob), 'bytes')
EOF
echo "media c: $(ls $O | wc -l) files in $O"
