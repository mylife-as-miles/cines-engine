"""Builds out/crownfall-meshy-tutorial.mp4: Gemini narration (tools/tts.py), PIL cards and captions, real gameplay
and the Meshy turntables, game soundtrack underneath, mixed to -16 LUFS / -1.5 dBTP."""
import json, os, re, subprocess, glob, sys
from PIL import Image, ImageDraw, ImageFont
P = '/home/user/cines-engine/claude-youtube/crownfall-meshy-tutorial'
T = '/home/user/cines-engine/claude-game/crownfall-open-game-jam-trailer/out'
U = T + '/uploads/'
FD = T + '/fonts/'
MUSIC = '/home/user/crownfall/main game/public/audio/soundtrack/sanguis-et-terra.mp3'
OUT = P + '/out'
W, H, FPS = 1920, 1080, 24
TEMPO, LEAD, GAP, TAIL = 1.07, 0.8, 0.45, 3.6
GOLD, WHITE = (226, 186, 106, 255), (255, 255, 255, 255)
S = json.load(open(P + '/tools/script.json'))
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(' '.join(cmd)[:3000]); print(r.stderr[-3000:]); sys.exit(1)
    return r
def dur(f):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).stdout)
def font(name, size, var):
    f = ImageFont.truetype(FD + name, size); f.set_variation_by_name(var); return f
CIN = lambda s: font('Cinzel-var.ttf', s, 'Bold')
ARC = lambda s, v='SemiBold': font('Archivo-var.ttf', s, v)

# ---- voice: speed each line slightly, measure ----
lines = S['lines']
for ln in lines:
    src, dst = OUT + '/vo/%s.wav' % ln['id'], OUT + '/vo/%s_t.wav' % ln['id']
    run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af', 'atempo=%s,aresample=48000' % TEMPO, '-ac', '1', dst])
    ln['d'] = dur(dst)
segs, t = [], 0.0
for i, ln in enumerate(lines):
    lead = LEAD if i == 0 else 0.0
    sd = lead + ln['d'] + (TAIL if i == len(lines) - 1 else GAP)
    sd = round(sd * FPS) / FPS
    segs.append({'ln': ln, 'start': t, 'dur': sd, 'vo_at': t + lead, 'lead': lead}); t += sd
TOTAL = t
print('total', TOTAL)

# ---- graphics ----
STEPS = ['Reference', 'Image to 3D', 'Smart topology', 'Auto-rig', 'Animation library', 'Blender export', 'In the game']
def plate(d, box, a=200, r=28):
    d.rounded_rectangle(box, r, fill=(10, 8, 6, a), outline=(226, 186, 106, 150), width=3)
def ctext(d, y, s, f, fill):
    w = d.textlength(s, font=f); d.text(((W - w) / 2, y), s, font=f, fill=fill)
def card(name, kicker, title, sub, step=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    plate(d, (180, 250, W - 180, 790), 215)
    ctext(d, 300, kicker, ARC(46, 'Bold'), GOLD)
    tf = CIN(108 if len(title) < 22 else 84)
    ctext(d, 375, title, tf, GOLD)
    for k, s in enumerate(sub):
        ctext(d, 530 + k * 66, s, ARC(52), WHITE)
    if step:
        x0, gap = 260, (W - 520) / 6
        for k in range(7):
            x = x0 + k * gap; on = (k + 1) == step; done = (k + 1) < step
            d.ellipse((x - 16, 718 - 16, x + 16, 718 + 16), fill=GOLD if (on or done) else (90, 80, 60, 255))
            if k < 6: d.line((x + 20, 718, x + gap - 20, 718), fill=(140, 120, 80, 255), width=3)
            if on:
                lf = ARC(30, 'Bold'); w = d.textlength(STEPS[k], font=lf); d.text((x - w / 2, 744), STEPS[k], font=lf, fill=WHITE)
    p = OUT + '/cards/%s.png' % name; im.save(p); return p
def badge(name, s):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = CIN(44)
    w = d.textlength(s, font=f); plate(d, (40, 36, 40 + w + 64, 36 + 84), 190, 18); d.text((72, 50), s, font=f, fill=GOLD)
    f2 = ARC(34, 'Bold'); s2 = 'Made with Meshy'; w2 = d.textlength(s2, font=f2)
    plate(d, (W - w2 - 104, 36, W - 40, 120), 190, 18); d.text((W - w2 - 72, 56), s2, font=f2, fill=WHITE)
    p = OUT + '/cards/%s.png' % name; im.save(p); return p
def caption(name, s):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ARC(64)
    w = d.textlength(s, font=f); x = (W - w) / 2; y = 940
    d.rounded_rectangle((x - 34, y - 18, x + w + 34, y + 92), 18, fill=(0, 0, 0, 185))
    d.text((x, y), s, font=f, fill=WHITE, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    p = OUT + '/cards/%s.png' % name; im.save(p); return p
def lower(name, s1, s2):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f1, f2 = CIN(54), ARC(42)
    w = max(d.textlength(s1, font=f1), d.textlength(s2, font=f2)); x = (W - w) / 2
    plate(d, (x - 50, 650, x + w + 50, 840), 215); ctext(d, 672, s1, f1, GOLD); ctext(d, 760, s2, f2, WHITE)
    p = OUT + '/cards/%s.png' % name; im.save(p); return p
def endcard():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 175)); d = ImageDraw.Draw(im)
    ctext(d, 200, 'CROWNFALL', CIN(150), GOLD)
    ctext(d, 400, 'Free to play in the browser', ARC(64, 'Bold'), WHITE)
    ctext(d, 485, 'on desktop and mobile', ARC(64, 'Bold'), WHITE)
    ctext(d, 610, 'Armies made with Meshy  ·  @MeshyAI', ARC(52), GOLD)
    ctext(d, 760, 'a film by Osita Miles', CIN(56), WHITE)
    p = OUT + '/cards/end.png'; im.save(p); return p

def chunks(text, n=40):
    words, out, cur = text.split(), [], ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
        if re.search(r'[.:;!?]$', cur) and len(cur) > 18:
            out.append(cur); cur = ''
    if cur: out.append(cur)
    return out
def at(text, phrase):     # fraction of the line where a phrase starts
    k = text.find(phrase); return max(0.0, k / len(text)) if k >= 0 else 0.0

TT = sorted(glob.glob(OUT + '/turntables/*.mp4'))
TTK = [f for f in TT if re.search(r'-k-', f)] or TT[:3]
TTO = [f for f in TT if f not in TTK]
def hud(src, ss): return (U + src, ss, 'hud')
def full(src, ss): return (U + src, ss, 'full')
# background pieces per line: (file, start, mode, seconds or None = rest)
def tt(name): return (OUT + '/turntables/%s.mp4' % name, 0, 'tt')
def fill(names, target):
    out, t = [], 0.0
    for n in names:
        if t >= target - 0.05: break
        d = min(3.0, target - t); out.append((tt(n), d)); t += d
    return out
MID3 = at(lines[2]['text'], 'at about fifteen') * lines[2]['d'] - 0.4
BG = {
 'L1': [(hud('violet-night-match.mp4', 20), 6.0), (full('four-kingdoms.mp4', 0.5), None)],
 'L2': [(full('match-intro-cards.mp4', 7.6), 7.5), (hud('violet-night-match.mp4', 5), None)],
 'L3': fill(['solforiz-lineup', 'korvenia-k-turntable', 'solforiz-q-turntable', 'korvenia-lineup', 'kwind09-n-turntable'], MID3)
       + [(tt('korvenia-k-wireframe'), 3.0), (tt('solforiz-k-wireframe'), 3.0), (tt('kwind09-k-wireframe'), 3.0),
          (tt('kwind09-lineup'), 3.0), (tt('solforiz-k-turntable'), 3.0), (tt('kwind09-k-turntable'), None)],
 'L4': [(tt('kwind09-n-attack'), 3.0), (tt('korvenia-k-turntable'), 3.0), (tt('kwind09-n-attack'), 3.0), (tt('kwind09-k-turntable'), None)],
 'L5': [(tt('kwind09-n-attack'), 3.0), (tt('kwind09-n-attack'), 3.0), (tt('korvenia-k-attack'), 7.25), (tt('kwind09-n-attack'), None)],
 'L6': ([((f, 0, 'tt'), 3.0) for f in TTO[2:4]] if len(TTO) > 2 else []) + [(hud('violet-night-match.mp4', 60), None)],
 'L7': [(hud('promotion-red.mp4', 0), 8.0), (hud('skull-sorcerer.mp4', 0), None)],
 'L8': [(hud('skull-sorcerer.mp4', 8), 6.0), (hud('violet-night-match.mp4', 76), 6.0), (hud('fire-spell-dragon.mp4', 10), 4.0), (hud('phoenix-summon.mp4', 6), None)],
 'L9': [((T + '/capture/mobile/phone-capture.mp4', 0, 'phone'), 2.9), (hud('violet-night-match.mp4', 30), None)],
}
CARDS = {  # line id: [(fraction, seconds, png)]
 'L1': [(0.0, 4.2, card('title', 'A MESHY TUTORIAL', "How we made Crownfall's armies", ['Korvenia  ·  Solforiz  ·  Kwind-09', 'from a drawing to a fighting chess piece']))],
 'L2': [(0.0, 3.2, card('s1', 'STEP 1', 'Reference', ['ChatGPT: an army lineup,', 'then one A-pose reference per figure'], 1))],
 'L3': [(0.0, 3.0, card('s2', 'STEP 2', 'Image to 3D', ['Meshy image-to-3D', 'model meshy-t2.5'], 2)),
        (None, 3.4, card('s3', 'STEP 3', 'Smart topology', ['about 15k triangles per figure', 'meshy-n1 texture, 2K WebP base colour'], 3))],
 'L4': [(0.0, 3.2, card('s4', 'STEP 4', 'Auto-rig', ['24-bone humanoid rig', 'LeftHand / RightHand carry the props'], 4))],
 'L5': [(0.0, 3.2, card('s5', 'STEP 5', 'Animation library', ['Meshy library clips:', 'idle  ·  attack  ·  walk  ·  death'], 5))],
 'L6': [(0.0, 3.2, card('s6', 'STEP 6', 'Blender export', ['Blender 5.2 script: army_game_export.py', 'rigged figure + one file per clip + baked still'], 6))],
 'L7': [(0.0, 3.6, card('fix', 'THE FIX', 'Hips 1–6 cm off', ["every clip's limb translations reset", "to the rig's rest pose  ·  baked still = no T-pose"]))],
 'L8': [(0.0, 3.2, card('s7', 'STEP 7', 'In the game', ['three.js binds each clip', 'onto the figure by bone name'], 7))],
}
LOWER = {'L8': [('Korvenia cost', 3.6, lower('cost', 'Meshy credits', 'Korvenia 201  ·  Solforiz 174')),
                ('The wyvern', 5.5, lower('cc', 'Not Meshy: the wyvern and the phoenix', 'CC BY models by other artists, credited in the game'))]}
BADGE = {'L2': 'Step 1 · Reference', 'L3': 'Steps 2–3 · Image to 3D', 'L4': 'Step 4 · Auto-rig', 'L5': 'Step 5 · Animation library',
         'L6': 'Step 6 · Blender export', 'L7': 'Step 6 · The fix', 'L8': 'Step 7 · In the game'}
L3_mid = at(lines[2]['text'], 'at about fifteen')
END = endcard()

def vf(mode):
    if mode == 'hud': return 'crop=780:439:220:230,scale=%d:%d:flags=lanczos' % (W, H)
    if mode == 'full': return 'scale=%d:%d:flags=lanczos' % (W, H)
    if mode == 'tt': return 'scale=%d:%d' % (W, H)
    if mode == 'phone': return 'scale=%d:-2,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=0x0a0806' % (W, W, H)

seglist = []
ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
for si, sg in enumerate(segs):
    ln = sg['ln']; lid = ln['id']; D = sg['dur']; vo0 = sg['lead']; vd = ln['d']
    if ONLY and lid not in ONLY:
        seglist.append(OUT + '/seg/%02d.mp4' % si); continue
    pieces = BG[lid]; fixed = sum(p[1] for p in pieces if p[1]); rest = max(1.0, D - fixed)
    cmd = ['ffmpeg', '-y', '-v', 'error']; fc = []; k = 0; labels = []
    for (src, ss, mode), sec in pieces:
        sec = sec or rest
        cmd += ['-ss', str(ss), '-t', str(sec + 0.5), '-i', src]
        fc.append('[%d:v]%s,fps=%d,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=12,trim=duration=%.3f,setpts=PTS-STARTPTS[p%d]' % (k, vf(mode), FPS, sec, k))
        labels.append('[p%d]' % k); k += 1
    fc.append('%sconcat=n=%d:v=1:a=0,trim=duration=%.3f,setpts=PTS-STARTPTS[bg]' % (''.join(labels), len(labels), D))
    ov = []   # (png, a, b, fade)
    if lid in BADGE: ov.append((badge('b_' + lid, BADGE[lid]), 0, D, False))
    for fr, sec, png in CARDS.get(lid, []):
        a = vo0 + (L3_mid if fr is None else fr) * vd - (0.4 if fr is None else 0)
        ov.append((png, max(0, a), min(D, max(0, a) + sec), True))
    for phrase, sec, png in LOWER.get(lid, []):
        a = vo0 + at(ln['text'], phrase) * vd; ov.append((png, a, min(D, a + sec), True))
    if lid == 'L9': ov.append((END, 2.9, D, True))
    cs = chunks(ln['text']); tot = sum(len(c) for c in cs); acc = 0
    for ci, c in enumerate(cs):
        a = vo0 + vd * acc / tot; acc += len(c); b = vo0 + vd * acc / tot
        if ci == len(cs) - 1: b = min(D, b + 0.3)
        ov.append((caption('c_%s_%02d' % (lid, ci), c), a, b, False))
    cur = '[bg]'
    for j, (png, a, b, fade) in enumerate(ov):
        cmd += ['-loop', '1', '-framerate', str(FPS), '-t', '%.3f' % D, '-i', png]
        src = '[%d:v]' % k
        if fade:
            fc.append('%sformat=rgba,fade=in:st=%.3f:d=0.3:alpha=1,fade=out:st=%.3f:d=0.3:alpha=1[f%d]' % (src, a, max(a, b - 0.3), j)); src = '[f%d]' % j
        fc.append("%s%soverlay=0:0:enable='between(t,%.3f,%.3f)'[o%d]" % (cur, src, a, b, j)); cur = '[o%d]' % j; k += 1
    fc.append('%sformat=yuv420p[v]' % cur)
    outp = OUT + '/seg/%02d.mp4' % si
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-t', '%.3f' % D, '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast',
            '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '3', outp]
    run(cmd); seglist.append(outp); print('seg', si, lid, '%.2f' % D, flush=True)

open(OUT + '/seg/list.txt', 'w').write(''.join("file '%s'\n" % s for s in seglist))
run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', OUT + '/seg/list.txt', '-c', 'copy', OUT + '/seg/video.mp4'])

# ---- audio ----
ins, fl = [], []
for i, sg in enumerate(segs):
    ins += ['-i', OUT + '/vo/%s_t.wav' % sg['ln']['id']]
    fl.append('[%d:a]adelay=%d|%d[a%d]' % (i, sg['vo_at'] * 1000, sg['vo_at'] * 1000, i))
n = len(segs)
fl.append('%samix=inputs=%d:normalize=0:duration=longest,apad,atrim=duration=%.3f[vo]' % (''.join('[a%d]' % i for i in range(n)), n, TOTAL))
ins += ['-stream_loop', '-1', '-i', MUSIC]
fl.append('[%d:a]aresample=48000,volume=0.16,afade=in:d=1.5,atrim=duration=%.3f,afade=out:st=%.3f:d=3[mu]' % (n, TOTAL, TOTAL - 3.2))
fl.append('[vo]asplit[vo1][vo2];[mu][vo2]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[duck];[vo1][duck]amix=inputs=2:normalize=0[mix]')
run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[mix]', '-ac', '2', '-ar', '48000', OUT + '/seg/mix.wav'])
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', OUT + '/seg/mix.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
m = json.loads(r.stderr[r.stderr.rfind('{'):])
ln2 = 'loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true' % (
    m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset'])
run(['ffmpeg', '-y', '-v', 'error', '-i', OUT + '/seg/video.mp4', '-i', OUT + '/seg/mix.wav', '-af', ln2 + ',aresample=48000',
     '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest',
     OUT + '/crownfall-meshy-tutorial.mp4'])
print('done', TOTAL)
