#!/usr/bin/env python3
"""TWELVE: put the whole film together from the best version of each take. Free, made here.

    python tools/assemble_film.py <cut.json> <out.mp4> [--width 3840] [--score score.wav] [--crf 16]

cut.json:
  {"lead_black_s": 2.0,
   "takes": [{"video": "out/takes/drafts/TAKE1_magi_spliced.mp4", "sound": "out/takes/drafts/take1_nomusic.wav",
              "first": 0, "last": 717, "pad_frames": 3}, ...],   # frames at 24 fps, inclusive; pad holds the last
   "tail_black_s": 7.0, "title": "TWELVE", "title_at_s": 0.0}   # title over the tail black, from title_at_s into it

Every take is brought to 24 fps (nearest frame) and to one frame, <width> wide and 2.333:1 (21:9): a take of another
shape is fitted by its width and centred, cropped top and bottom if taller, black bars if shorter. Scaling is
Lanczos. The takes' own sound (dialogue bus) is cut on the same frames with 10 ms crossfades; the score (film time,
tools/score_render.py) is laid under it 11 LU below the dialogue, as tools/mix_takes.py does; the whole is brought
to -20 LUFS with a true peak no higher than -1 dBTP. The tail is silent; the title is white on black, centred, still.
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
import soundfile as sf

SR = 48000
FPS = 24


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def lufs(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])


def main():
    cut = json.load(open(sys.argv[1])); out = sys.argv[2]
    W = int(opt('--width', 3840)); H = int(round(W / (21 / 9) / 2) * 2)
    score = opt('--score', None); crf = opt('--crf', '16')
    lead, tail = float(cut.get('lead_black_s', 2.0)), float(cut.get('tail_black_s', 7.0))
    with tempfile.TemporaryDirectory() as td:
        # ---- picture: one segment per piece, all the same size and rate, then joined
        segs = []
        def black(sec, name, title=None, cards=None):
            p = '%s/%s.mp4' % (td, name)
            vf = 'format=yuv420p'
            if cards:
                # the end cards in the silent tail, one at a time, each faded in and out over 0.25 s
                parts = []
                for c in cards:
                    t0, t1, size = float(c['t0']), float(c['t1']), int(H * float(c.get('size', 0.055)))
                    font = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
                    al = ("if(lt(t,%.3f),0,if(lt(t,%.3f),(t-%.3f)/0.25,if(lt(t,%.3f),1,if(lt(t,%.3f),(%.3f-t)/0.25,0))))"
                          % (t0, t0 + 0.25, t0, t1 - 0.25, t1, t1))
                    parts.append("drawtext=fontfile=%s:text='%s':fontcolor=white:fontsize=%d:x=(w-text_w)/2:y=(h-text_h)/2:alpha='%s'"
                                 % (font, c['text'], size, al))
                vf = ','.join(parts) + ',format=yuv420p'
            elif title:
                font = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
                vf = ("drawtext=fontfile=%s:text='%s':fontcolor=white:fontsize=%d:x=(w-text_w)/2:y=(h-text_h)/2:"
                      "enable='gte(t,%.3f)',format=yuv420p" % (font, title, H // 9, float(cut.get('title_at_s', 0.0))))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=black:s=%dx%d:r=%d:d=%.3f' % (W, H, FPS, sec),
                            '-vf', vf, '-c:v', 'libx264', '-crf', crf, '-preset', 'medium', '-r', str(FPS), p], check=True)
            return p
        if lead > 0: segs.append(black(lead, 'lead'))
        for k, t in enumerate(cut['takes']):
            p = '%s/take%d.mp4' % (td, k)
            pad = int(t.get('pad_frames', 0))
            n = t['last'] - t['first'] + 1 + pad
            vf = ('fps=%d,trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,' % (FPS, t['first'], t['last'] + 1)
                  + ('tpad=stop_mode=clone:stop=%d,' % pad if pad else '')
                  + 'scale=%d:-2:flags=lanczos,crop=%d:min(ih\\,%d),pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,setsar=1,format=yuv420p'
                  % (W, W, H, W, H))
            for c in t.get('cards', []):
                # a credit over the picture, take-local seconds after the trim, faded in and out over 0.3 s
                t0, t1, size = float(c['t0']), float(c['t1']), int(H * float(c.get('size', 0.05)))
                font = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
                al = ("if(lt(t,%.3f),0,if(lt(t,%.3f),(t-%.3f)/0.3,if(lt(t,%.3f),1,if(lt(t,%.3f),(%.3f-t)/0.3,0))))"
                      % (t0, t0 + 0.3, t0, t1 - 0.3, t1, t1))
                vf += (",drawtext=fontfile=%s:text='%s':fontcolor=white:fontsize=%d:x=(w-text_w)/2:y=h*%.3f-text_h/2:"
                       "shadowcolor=black@0.6:shadowx=2:shadowy=2:alpha='%s'" % (font, c['text'], size, float(c.get('y', 0.86)), al))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t['video'], '-vf', vf, '-an', '-c:v', 'libx264', '-crf', crf,
                            '-preset', 'medium', '-r', str(FPS), p], check=True)
            got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                                      'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())
            print('take %d: %s frames %d-%d -> %d frames (wanted %d)' % (k + 1, os.path.basename(t['video']), t['first'], t['last'], got, n))
            segs.append(p)
        if tail > 0: segs.append(black(tail, 'tail', cut.get('title'), cut.get('tail_cards')))
        lst = '%s/list.txt' % td
        open(lst, 'w').write(''.join("file '%s'\n" % s for s in segs))
        pic = '%s/picture.mp4' % td
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', pic], check=True)
        # ---- sound
        span = lambda t: (t['last'] - t['first'] + 1 + int(t.get('pad_frames', 0))) / FPS
        total = lead + sum(span(t) for t in cut['takes']) + tail
        N = int(round(total * SR)); dia = np.zeros((N, 2)); pos = lead; xf = int(0.010 * SR)
        for k, t in enumerate(cut['takes']):
            x, sr = sf.read(t['sound'], always_2d=True); assert sr == SR
            if x.shape[1] == 1: x = np.repeat(x, 2, axis=1)
            s0, s1 = int(round(t['first'] / FPS * SR)), int(round((t['last'] + 1 + int(t.get('pad_frames', 0))) / FPS * SR))
            # A take followed by another runs xf past its cut, so its fade-out overlaps the next take's fade-in
            # (fades laid end to end leave a notch; WoH LESSONS 56). Where the take's sound file is shorter than
            # its place in the cut (a held last frame), it goes on with its own last moments played backwards
            # rather than zeros: zeros left a click and an 80 ms hole at take 1's end (5 December 2026).
            want = s1 - s0 + (xf if k < len(cut['takes']) - 1 else 0)
            seg = x[s0:s0 + want]
            while len(seg) < want:
                m = min(want - len(seg), len(seg))
                seg = np.vstack([seg, seg[-m:][::-1]])
            w = np.ones(len(seg)); w[:xf] = np.linspace(0, 1, xf); w[-xf:] = np.linspace(1, 0, xf)
            p = int(round(pos * SR)); seg = seg[:N - p]; dia[p:p + len(seg)] += seg * w[:len(seg), None]
            pos += span(t)
        mix = dia.copy()
        sf.write(td + '/dia.wav', dia, SR, subtype='PCM_24')
        if score:
            sc, sr = sf.read(score, always_2d=True); assert sr == SR
            sc = sc[:N] if len(sc) >= N else np.vstack([sc, np.zeros((N - len(sc), 2))])
            sf.write(td + '/sc.wav', sc, SR, subtype='PCM_24')
            di, _ = lufs(td + '/dia.wav'); si, _ = lufs(td + '/sc.wav')
            mix = dia + sc * 10 ** ((di - 11.0 - si) / 20)
        mix[int(round((total - tail) * SR)):] = 0.0
        sf.write(td + '/mix.wav', mix, SR, subtype='PCM_24')
        mi, mtp = lufs(td + '/mix.wav'); g = -20.0 - mi
        if mtp + g > -1.0: g = -1.0 - mtp
        sf.write(td + '/mix.wav', mix * 10 ** (g / 20), SR, subtype='PCM_24')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pic, '-i', td + '/mix.wav', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', out], check=True)
        fi, ftp = lufs(out)
    print('wrote %s: %dx%d, %.2f s; sound %.1f LUFS, true peak %.1f dBTP' % (out, W, H, total, fi, ftp))


if __name__ == '__main__':
    main()
