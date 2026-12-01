#!/usr/bin/env python3
"""TWELVE: bring a new take into the film in one command: checks, mark out, music out, the join, Anna laid in,
the grade. Free, made here (ffmpeg, OpenCV, librosa, Whisper run locally). Written for take 4 (prompts/seq/S4.md).

    /root/leonxlnx/earshot/.venv/bin/python tools/intake_take.py <take.mp4> [options]

Run from ai-film/twelve. Writes, under out/takes/drafts/:
    TAKE4_draft1.mp4        the take as it came
    TAKE4_nomark.mp4        the CapCut AI mark painted out (tools/mark_paint.py)
    take4.wav               its own sound, 48 kHz stereo
    take4_nomusic.wav       the model's music out (tools/remove_held_music.py), except where that blurs words
    take4_sound.wav         the take's sound with the music out and Anna's L08 laid in (if it fits): 48 kHz stereo,
                            on the take's own timeline (frame 0 = 0 s), as tools/mix_takes.py and the cut expect
    TAKE4_graded.mp4        the film's look (tools/look_grade.py, default settings, no push-in), with take4_sound.wav
    take4_check/            contact sheets, zoom crops, the words heard, red/face findings, intake_report.txt/.json

Steps:
 1. Checks against S4. Words: hear.py's transcript, plus a word-timed pass (Whisper small) lined up against the
    nine expected lines (L09 to L17), each found once, in order. Picture: 1 fps contact sheets; Daniel's rear view
    beside refs/C02_daniel_sheet.jpg; any face the OpenCV detectors find; red pixels outside the box (or any red
    before the gate); 2x crops of the gatepost (box, card, hand and ring) from 15 to 28 s. Writing and the ring
    on his LEFT hand are read by eye on the sheets: the report lists which sheet shows what.
 2. The mark painted out, checked at 4x (before/after crops) and measured (lettering pixels left in the box).
 3. The model's music out of the whole take; the words are heard again and every line that reads worse is given
    back its own sound (that span is skipped) and the music is taken out again around it. --protect a-b skips more.
 4. The join from take 3 (which ends in the dark of the wall, frame 514): tools/join_edges.py on frames 0-40; the
    first frame to use is two frames before the first lit one (edit/JOINS.md); the end is measured too (his coat).
    A strip shows take 3's last frames then take 4's first.
 5. Anna's L08 ("She won't sleep. She's singing the whole song to the tree."): audio/dialogue/L08_anna_phone.wav
    if it is there, else cut from take 3's sound (out/takes/drafts/take3_nomusic.wav, 24.85-25.85 s and
    27.15-30.05 s, 0.4 s apart, band-limited 300-3400 Hz). Where Daniel's "All twelve days?" starts in take 4 is
    found (word time, then the voice's onset). If she fits between the cut and his line (ending --gap s before
    him), she is laid in at the level of the take's own Anna; if not, nothing is guessed: the report gives the
    exact timings and two options (hold the dark longer before take 4 / slide his line later, which is possible
    because his face is never seen) and writes a preview of the second where it does not collide with L10.
 6. The grade.

Options: --take N (4) · --prev <take 3 video> (out/takes/drafts/TAKE3_nomark.mp4) · --prev-last 514 ·
--anna <wav> · --protect A-B (repeatable) · --gap 0.35 (s between Anna's end and his line) · --skip-grade ·
--skip-checks (no sheets or face/red pass).
"""
import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys

import cv2
import numpy as np
import soundfile as sf
import librosa
from scipy import signal

PY = '/root/leonxlnx/earshot/.venv/bin/python'
HEAR = '../the-weight-of-heaven/tools/hear.py'
D = 'out/takes/drafts/'
SR = 48000

LINES = [  # S4 in order: (id, who, words)
    ('L09', 'Daniel', 'All twelve days?'),
    ('L10', 'Anna', "She's on three. Listen."),
    ('L11', 'Child', 'three French hens, two turtle doves, and a partridge in a pear tree.'),
    ('L12', 'Daniel', 'I can hear her.'),
    ('L13', 'Child', 'On the fourth day of Christmas my true love sent to me: four calling birds, three French hens, '
                     'two turtle doves, and a partridge in a pear tree.'),
    ('L14', 'Daniel', "Somebody's left us a present."),
    ('L15', 'Anna', 'Who?'),
    ('L16', 'Daniel', "Doesn't say. There's just a V."),
    ('L17', 'Anna', "We don't know a V."),
]
L08 = "She won't sleep. She's singing the whole song to the tree."

REPORT = []


def say(*a):
    s = ' '.join(str(v) for v in a)
    print(s, flush=True)
    REPORT.append(s)


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                          'stream=width,height,r_frame_rate,nb_read_packets', '-of', 'json', path],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)['streams'][0]
    n, d = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(n) / float(d), int(s['nb_read_packets'])


# ------------------------------------------------------------------------------------------------------ words
def norm(text):
    text = text.lower().replace('’', "'")
    return [w for w in re.sub(r"[^a-z0-9' ]+", ' ', text).replace("'", '').split() if w]


_ASR = {}


def words_timed(wav16, model='openai/whisper-small'):
    """[(word, start, end)] for a 16 kHz mono wav, Whisper with word timestamps; [] if it cannot."""
    try:
        if model not in _ASR:
            from transformers import pipeline
            _ASR[model] = pipeline('automatic-speech-recognition', model=model, device='cpu')
        x, sr = sf.read(wav16, dtype='float32')
        out = _ASR[model]({'raw': x, 'sampling_rate': sr}, return_timestamps='word', chunk_length_s=30,
                          generate_kwargs={'language': 'en', 'task': 'transcribe'})
        res = []
        for c in out.get('chunks', []):
            a, b = c['timestamp']
            for w in norm(c['text']):
                res.append((w, float(a or 0), float(b if b is not None else (a or 0) + 0.3)))
        return res
    except Exception as e:  # noqa: BLE001
        say('  (word-timed pass failed: %s)' % e)
        return []


def align(words):
    """Find each expected line in the heard words, in order. -> {id: dict(score, start, end, heard, repeats)}"""
    toks = [w for w, _, _ in words]
    res, cur = {}, 0
    for lid, who, text in LINES:
        ref = norm(text)
        best = (0.0, None, None)
        for i in range(cur, min(len(toks), cur + 60)):
            for L in range(max(1, len(ref) - 3), len(ref) + 4):
                j = i + L
                if j > len(toks):
                    break
                r = difflib.SequenceMatcher(None, ref, toks[i:j]).ratio()
                if r > best[0] + 1e-9:
                    best = (r, i, j)
        r, i, j = best
        if i is not None and r >= 0.45:
            res[lid] = dict(who=who, score=round(r, 2), start=words[i][1], end=words[j - 1][2],
                            heard=' '.join(toks[i:j]), repeats=0, span=(i, j))
            cur = j
        else:
            res[lid] = dict(who=who, score=round(r, 2), start=None, end=None, heard='', repeats=0, span=None)
    # a repeat: the same line heard again, nearly whole, in words no other line was matched to
    used = np.zeros(len(toks), bool)
    for v in res.values():
        if v['span']:
            used[v['span'][0]:v['span'][1]] = True
    for lid, who, text in LINES:
        ref = norm(text)
        if res[lid]['span'] is None:
            continue
        for k in range(len(toks)):
            kk = min(len(toks), k + len(ref))
            if not used[k:kk].any() and kk - k >= max(1, len(ref) - 1) and \
                    difflib.SequenceMatcher(None, ref, toks[k:kk]).ratio() >= 0.8:
                res[lid]['repeats'] = 1
                break
    return res


def to16(src, dst):
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', '16000', dst])


def hear(path, log):
    r = subprocess.run([PY, HEAR, path], capture_output=True, text=True)
    txt = r.stdout + (r.stderr[-800:] if r.returncode else '')
    open(log, 'w').write(txt)
    return txt.strip()


def words_report(al, title):
    say(title)
    for lid, who, text in LINES:
        a = al[lid]
        if a['start'] is None:
            say('  %s %-6s MISSING   "%s"' % (lid, who, text))
        else:
            flag = '' if a['score'] >= 0.85 else '  <- differs'
            flag += '  <- REPEATED' if a['repeats'] else ''
            say('  %s %-6s %5.2f-%5.2f s  match %.2f  heard "%s"%s' % (lid, who, a['start'], a['end'], a['score'],
                                                                       a['heard'], flag))


# --------------------------------------------------------------------------------------------------- picture
def grab(path, t, scale=None):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = cap.read()
    cap.release()
    return f if ok else None


def frames_at(path, idx):
    cap = cv2.VideoCapture(path)
    out, i, want = {}, 0, set(idx)
    while want:
        ok, f = cap.read()
        if not ok:
            break
        if i in want:
            out[i] = f
            want.discard(i)
        i += 1
    cap.release()
    return out


def label(img, text):
    img = img.copy()
    cv2.putText(img, text, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(img, text, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def tile(imgs, cols):
    h, w = imgs[0].shape[:2]
    rows = (len(imgs) + cols - 1) // cols
    out = np.zeros((rows * h, cols * w, 3), np.uint8)
    for k, im in enumerate(imgs):
        im = cv2.resize(im, (w, h))
        out[(k // cols) * h:(k // cols + 1) * h, (k % cols) * w:(k % cols + 1) * w] = im
    return out


def sheets(path, ck, fps, n):
    W, H = probe(path)[:2]
    times = [t + 0.5 for t in range(int(n / fps))]
    idx = [int(t * fps) for t in times]
    fr = frames_at(path, idx)
    small = [label(cv2.resize(fr[i], (W // 2, H // 2)), '%.1fs f%d' % (i / fps, i)) for i in idx if i in fr]
    half = (len(small) + 1) // 2
    cv2.imwrite(ck + 'sheet_a.jpg', tile(small[:half], 3), [cv2.IMWRITE_JPEG_QUALITY, 88])
    cv2.imwrite(ck + 'sheet_b.jpg', tile(small[half:], 3), [cv2.IMWRITE_JPEG_QUALITY, 88])
    # the gatepost at 2x: box, card, the hand and its ring (middle of the frame)
    zt = [15, 17, 18.5, 19.5, 20.5, 21.5, 22.5, 23.5, 24.5, 25.5, 26.5, 27.5]
    zi = [min(n - 1, int(t * fps)) for t in zt]
    zf = frames_at(path, zi)
    x0, x1, y0, y1 = int(W * .25), int(W * .75), int(H * .15), int(H * .95)
    crops = [label(cv2.resize(zf[i][y0:y1, x0:x1], ((x1 - x0) * 2 // 2, (y1 - y0) * 2 // 2),
                              interpolation=cv2.INTER_LANCZOS4), '%.1fs' % (i / fps)) for i in zi if i in zf]
    cv2.imwrite(ck + 'gatepost_zoom.jpg', tile(crops, 3), [cv2.IMWRITE_JPEG_QUALITY, 90])
    big = [cv2.resize(zf[i][y0:y1, x0:x1], ((x1 - x0) * 2, (y1 - y0) * 2), interpolation=cv2.INTER_LANCZOS4)
           for i in zi[5:9] if i in zf]
    cv2.imwrite(ck + 'card_hand_2x.jpg', tile([label(b, '%.1fs' % (zi[5 + k] / fps)) for k, b in enumerate(big)], 2),
                [cv2.IMWRITE_JPEG_QUALITY, 92])
    # Daniel from behind beside his sheet
    ref = cv2.imread('refs/C02_daniel_sheet.jpg')
    di = [int(t * fps) for t in (1.5, 4, 8, 11, 13.5)]
    df = frames_at(path, di)
    rh = H
    ref = cv2.resize(ref, (int(ref.shape[1] * rh / ref.shape[0]), rh))
    row = tile([label(df[i], '%.1fs' % (i / fps)) for i in di if i in df], 3)
    pad = np.zeros((row.shape[0], ref.shape[1], 3), np.uint8)
    pad[:rh] = ref
    cv2.imwrite(ck + 'daniel_vs_sheet.jpg', np.hstack([pad, row]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    say('  sheets: %ssheet_a.jpg, sheet_b.jpg (1 fps: writing, red, faces, continuity), gatepost_zoom.jpg and '
        'card_hand_2x.jpg (the box, the V, his left hand and the ring), daniel_vs_sheet.jpg' % ck)


def red_and_faces(path, ck, fps):
    """Red outside the box, and faces. Sampled every 3rd frame."""
    cas = [cv2.CascadeClassifier(cv2.data.haarcascades + n) for n in
           ('haarcascade_frontalface_default.xml', 'haarcascade_profileface.xml')]
    cap = cv2.VideoCapture(path)
    i, red_rows, faces, worst = 0, [], [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % 3 == 0:
            hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
            h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
            m = (((h <= 8) | (h >= 172)) & (s >= 110) & (v >= 50)).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
            n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
            blobs = sorted([(st[k, cv2.CC_STAT_AREA], k) for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 25],
                           reverse=True)
            if blobs:
                main_area, mk = blobs[0]
                mx, my, mw, mh = st[mk, :4]
                others = [b for b in blobs[1:] if not (
                    mx - mw * .5 <= cen[b[1]][0] <= mx + mw * 1.5 and my - mh * .5 <= cen[b[1]][1] <= my + mh * 1.5)]
                red_rows.append((i, int(main_area), (int(mx), int(my), int(mw), int(mh)),
                                 [(int(a), int(cen[k][0]), int(cen[k][1])) for a, k in others]))
                if others or (i / fps < 12.0):
                    worst.append((len(others) * 1000 + main_area, i))
            if i % 6 == 0:
                g = cv2.equalizeHist(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
                for c in cas:
                    for (x, y, w, hh) in c.detectMultiScale(g, 1.1, 6, minSize=(36, 36)):
                        faces.append((i, int(x), int(y), int(w), int(hh)))
                gf = cv2.flip(g, 1)
                for (x, y, w, hh) in cas[1].detectMultiScale(gf, 1.1, 6, minSize=(36, 36)):
                    faces.append((i, int(g.shape[1] - x - w), int(y), int(w), int(hh)))
        i += 1
    cap.release()
    # red: when does it first appear, and anything outside the main blob
    if red_rows:
        first = red_rows[0][0]
        say('  red: first seen at %.2f s (frame %d); largest red blob from then on is taken as the box' %
            (first / fps, first))
        early = [r for r in red_rows if r[0] / fps < 12.0]
        if early:
            say('  red BEFORE the gate (0-12 s), %d sampled frames, e.g. frame %d area %d px at %s' %
                (len(early), early[0][0], early[0][1], early[0][2]))
        stray = [r for r in red_rows if r[3]]
        if stray:
            say('  red away from the box in %d sampled frames: %s' % (len(stray), '; '.join(
                'f%d %s' % (r[0], r[3][:3]) for r in stray[:6])))
        if not early and not stray:
            say('  red: only one red thing in frame, from %.1f s on (read the sheets for what it is)' % (first / fps))
        worst = [k for _, k in sorted(worst, reverse=True)[:6]]
        if worst:
            fr = frames_at(path, worst)
            ims = []
            for k in worst:
                f = fr[k].copy()
                hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
                m = ((hsv[..., 0] <= 8) | (hsv[..., 0] >= 172)) & (hsv[..., 1] >= 110) & (hsv[..., 2] >= 50)
                f[m] = (0, 255, 0)
                ims.append(label(cv2.resize(f, (f.shape[1] // 2, f.shape[0] // 2)), 'red->green f%d' % k))
            cv2.imwrite(ck + 'red_check.jpg', tile(ims, 2), [cv2.IMWRITE_JPEG_QUALITY, 88])
            say('  red shown in green: %sred_check.jpg' % ck)
    else:
        say('  red: NONE found in the take (the box should be red)')
    # faces
    if faces:
        by = {}
        for fc in faces:
            by.setdefault(fc[0], []).append(fc)
        say('  face detector hits in %d of the sampled frames (look: a face of Daniel must never show): %s' % (
            len(by), ', '.join('%.1fs' % (k / fps) for k in sorted(by)[:12])))
        ks = sorted(by)[:8]
        fr = frames_at(path, ks)
        ims = []
        for k in ks:
            f = fr[k].copy()
            for (_, x, y, w, hh) in by[k]:
                cv2.rectangle(f, (x, y), (x + w, y + hh), (0, 255, 255), 2)
            ims.append(label(cv2.resize(f, (f.shape[1] // 2, f.shape[0] // 2)), 'f%d' % k))
        cv2.imwrite(ck + 'faces.jpg', tile(ims, 2), [cv2.IMWRITE_JPEG_QUALITY, 88])
        say('  boxes drawn on %sfaces.jpg (detector hits are often snow or a window: judge by eye)' % ck)
    else:
        say('  faces: none found by the detectors')
    return red_rows, faces


def mark_residual(path, box=(6, 8, 82, 31)):
    x0, y0, x1, y1 = box
    cap = cv2.VideoCapture(path)
    diffs, i = [], 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % 3 == 0:
            g = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
            diffs.append(g - cv2.GaussianBlur(g, (0, 0), 3.0))
        i += 1
    cap.release()
    return int((np.median(np.array(diffs), axis=0) > 2.5).sum())


def mark_zoom(before, after, out, fps, n):
    idx = [int(n * .1), int(n * .5), int(n * .9)]
    a, b = frames_at(before, idx), frames_at(after, idx)
    rows = []
    for i in idx:
        ca = cv2.resize(a[i][0:48, 0:130], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
        cb = cv2.resize(b[i][0:48, 0:130], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
        rows.append(np.hstack([label(ca, 'before f%d' % i), np.full((ca.shape[0], 6, 3), 255, np.uint8),
                               label(cb, 'after')]))
    cv2.imwrite(out, np.vstack(rows))


# ------------------------------------------------------------------------------------------------------ sound
def remove_music(src, dst, spans):
    shutil.copy(src, dst)
    for a, b in spans:
        r = subprocess.run([PY, 'tools/remove_held_music.py', dst, dst, '%.3f' % a, '%.3f' % b],
                           capture_output=True, text=True, check=True)
        say('   ', r.stdout.strip())


def subtract(span, holes, min_len=1.0):
    out = [list(span)]
    for a, b in sorted(holes):
        nxt = []
        for c, d in out:
            if b <= c or a >= d:
                nxt.append([c, d])
            else:
                if a > c:
                    nxt.append([c, a])
                if b < d:
                    nxt.append([b, d])
        out = nxt
    return [(c, d) for c, d in out if d - c >= min_len]


def onset(x, sr, t_guess, lo=0.6, hi=0.35):
    """The voice's start near t_guess: speech band energy rising 12 dB over the quiet before it."""
    b = signal.butter(4, [200, 3500], 'bandpass', fs=sr, output='sos')
    y = signal.sosfiltfilt(b, x)
    hop = int(sr * 0.01)
    e = 10 * np.log10(np.convolve(y ** 2, np.ones(hop * 2) / (hop * 2), 'same')[::hop] + 1e-12)
    a, z = int(max(0, t_guess - lo) / 0.01), int((t_guess + hi) / 0.01)
    seg = e[a:z]
    if len(seg) < 10:
        return t_guess
    floor = np.percentile(e[max(0, a - 60):a + 10], 20) if a > 0 else np.percentile(seg, 10)
    above = np.where(seg > floor + 12)[0]
    return (a + above[0]) * 0.01 if len(above) else t_guess


def speech_rms(x, sr, a, b):
    seg = x[int(a * sr):int(b * sr)]
    if len(seg) < sr * 0.1:
        return None
    hop = int(sr * 0.02)
    fr = np.array([np.sqrt(np.mean(seg[k:k + hop] ** 2)) for k in range(0, len(seg) - hop, hop)])
    top = fr[fr > np.percentile(fr, 50)]
    return float(np.sqrt(np.mean(top ** 2))) if len(top) else None


def anna_line(path_json_or_none):
    p = 'audio/dialogue/L08_anna_phone.wav'
    if path_json_or_none:
        p = path_json_or_none
    if os.path.exists(p):
        y, sr = librosa.load(p, sr=SR, mono=True)
        say('  Anna L08 from %s (%.2f s)' % (p, len(y) / SR))
        return y, p
    src = D + 'take3_nomusic.wav'
    x, sr = librosa.load(src, sr=SR, mono=True)
    sos = signal.butter(4, [300, 3400], 'bandpass', fs=SR, output='sos')
    parts = []
    for a, b in ((24.85, 25.85), (27.15, 30.05)):
        seg = signal.sosfiltfilt(sos, x[int(a * SR):int(min(b, len(x) / SR) * SR)])
        f = int(0.015 * SR)
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        parts.append(seg)
    y = np.concatenate([parts[0], np.zeros(int(0.4 * SR)), parts[1]])
    say('  Anna L08: %s is not there yet; cut from %s (24.85-25.85 + 27.15-30.05 s, 0.4 s apart, 300-3400 Hz): '
        '%.2f s' % (p, src, len(y) / SR))
    return y, src + ' (cut, band-limited)'


# ------------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('--take', type=int, default=4)
    ap.add_argument('--prev', default=D + 'TAKE3_nomark.mp4')
    ap.add_argument('--prev-last', type=int, default=514)
    ap.add_argument('--anna')
    ap.add_argument('--protect', action='append', default=[])
    ap.add_argument('--gap', type=float, default=0.35)
    ap.add_argument('--skip-grade', action='store_true')
    ap.add_argument('--skip-checks', action='store_true')
    ap.add_argument('--out', default=D, help='where the outputs go (default out/takes/drafts/)')
    a = ap.parse_args()
    T = a.take
    O = a.out.rstrip('/') + '/'
    os.makedirs(O, exist_ok=True)
    ck = O + 'take%d_check/' % T
    os.makedirs(ck, exist_ok=True)
    draft = O + 'TAKE%d_draft1.mp4' % T
    if os.path.abspath(a.src) != os.path.abspath(draft):
        shutil.copy(a.src, draft)
    W, H, fps, n = probe(draft)
    say('TAKE %d: %s  %dx%d, %.3f fps, %d frames (%.2f s)' % (T, draft, W, H, fps, n, n / fps))
    if (W, H) != (992, 432) or abs(fps - 24) > 0.01:
        say('  NOTE: the other takes are 992x432 at 24 fps; mark_paint\'s box and the join figures assume that')

    # 1. words in the take as it came
    raw = O + 'take%d.wav' % T
    run(['ffmpeg', '-v', 'error', '-y', '-i', draft, '-vn', '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_s24le', raw])
    w16 = ck + 'take%d_16k.wav' % T
    to16(raw, w16)
    say('\n1. WORDS (hear.py, Whisper base):')
    for line in hear(w16, ck + 'hear_raw.txt').splitlines():
        say('  ' + line)
    words = words_timed(w16)
    json.dump(words, open(ck + 'words_raw.json', 'w'))
    al0 = align(words)
    words_report(al0, '  word-timed (Whisper small), against S4:')

    say('\n1. PICTURE:')
    if not a.skip_checks:
        sheets(draft, ck, fps, n)
        red_and_faces(draft, ck, fps)
    say('  by eye on the sheets: Daniel from behind as his sheet (never his face); both hands bare; the hammered band '
        'on his LEFT ring finger; one closed red box, its card with one black V; no other writing; no other red')

    # 2. the mark
    say('\n2. MARK:')
    nomark = O + 'TAKE%d_nomark.mp4' % T
    before = mark_residual(draft)
    r = subprocess.run([PY, 'tools/mark_paint.py', draft, nomark], capture_output=True, text=True, check=True)
    say('  ' + r.stdout.strip().replace('\n', '\n  '))
    after = mark_residual(nomark)
    mark_zoom(draft, nomark, ck + 'mark_4x.png', fps, n)
    say('  lettering pixels in the box: %d before, %d after; 4x crops: %smark_4x.png' % (before, after, ck))

    # 3. the music
    say('\n3. MUSIC OUT:')
    dur = sf.info(raw).duration
    holes = []
    for p in a.protect:
        x0, x1 = (float(v) for v in p.split('-'))
        holes.append((x0, x1))
    nomusic = O + 'take%d_nomusic.wav' % T
    al1 = None
    for attempt in range(3):
        spans = subtract((0.0, dur), holes)
        say('  pass %d: taking the held music out of %s; left as it came: %s' % (
            attempt + 1, ', '.join('%.2f-%.2f' % s for s in spans) or 'nothing',
            ', '.join('%.2f-%.2f' % h for h in sorted(holes)) or 'nothing'))
        remove_music(raw, nomusic, spans)
        to16(nomusic, ck + 'nomusic_16k.wav')
        al1 = align(words_timed(ck + 'nomusic_16k.wav'))
        worse = []
        for lid, who, text in LINES:
            b0, b1 = al0[lid], al1[lid]
            if b0['start'] is None:
                continue
            if b1['start'] is None or b1['score'] < b0['score'] - 0.08:
                span = (max(0, b0['start'] - 0.3), min(dur, b0['end'] + 0.3))
                if not any(h[0] <= span[0] and h[1] >= span[1] for h in holes):
                    worse.append((lid, b0['score'], b1['score'], span))
        if not worse:
            break
        for lid, s0, s1, span in worse:
            say('  %s reads worse with the music out (%.2f -> %.2f): its span %.2f-%.2f s is left as it came' % (
                lid, s0, s1, span[0], span[1]))
            holes.append(span)
    words_report(al1, '  words after the music is out:')
    say('  hear.py on the music-out sound:')
    for line in hear(ck + 'nomusic_16k.wav', ck + 'hear_nomusic.txt').splitlines():
        say('    ' + line)

    # 4. the join
    say('\n4. JOIN from take 3:')
    r = subprocess.run([PY, 'tools/join_edges.py', draft, '0', '40'], capture_output=True, text=True, check=True)
    open(ck + 'join_start.txt', 'w').write(r.stdout)
    rows = []
    for line in r.stdout.splitlines():
        m = re.match(r'f\s*(\d+)\s+mean\s+([\d.]+)\s+dark\s+([\d.]+)\s+(.*)', line)
        if m:
            rows.append((int(m.group(1)), float(m.group(2)), float(m.group(3)), m.group(4)))
    for row in rows[:16]:
        say('  f%-3d mean %5.1f dark %.2f  %s' % row)
    dark_idx = [k for k, _, _, rng in rows if rng == 'all dark']
    if dark_idx:
        first_lit = next((k for k, _, _, rng in rows if k > dark_idx[0] and rng != 'all dark'), None)
        first = max(dark_idx[0], (first_lit if first_lit is not None else 0) - 2)
        say('  fully dark from frame %d; first lit frame %s; FIRST FRAME TO USE: %d (two before the first lit)' % (
            dark_idx[0], first_lit, first))
    else:
        cand = [k for k, _, d, _ in rows if d >= 0.85]
        first = cand[0] if cand else 0
        first_lit = None
        say('  never fully dark in frames 0-39; first frame at least 0.85 dark: %s -> FIRST FRAME TO USE: %d%s' % (
            cand[0] if cand else 'none', first, '' if cand else ' (no dark at all: overlap 4 frames inside take 3\'s '
                                                                 'dark, edit/JOINS.md)'))
    lits = [(k, rng) for k, _, _, rng in rows if rng.startswith('lit')]
    if len(lits) >= 3:
        def lo_hi(s):
            v = re.findall(r'([\d.]+)-([\d.]+)', s)[0]
            return float(v[0]), float(v[1])
        l0, l1 = lo_hi(lits[0][1]), lo_hi(lits[min(4, len(lits) - 1)][1])
        way = 'uncovering from the right, the dark leaving to the LEFT (as written)' if l1[0] < l0[0] - 0.02 else \
            'uncovering from the left, the dark leaving to the RIGHT (motion reverses at the cut)' if l1[1] > l0[1] + .02 \
            else 'no clear travel'
        say('  the edge: lit %s at f%d, %s at f%d: %s' % (lits[0][1][4:], lits[0][0], lits[min(4, len(lits) - 1)][1][4:],
                                                       lits[min(4, len(lits) - 1)][0], way))
    r2 = subprocess.run([PY, 'tools/join_edges.py', draft, str(max(0, n - 40)), str(n)], capture_output=True,
                        text=True, check=True)
    open(ck + 'join_end.txt', 'w').write(r2.stdout)
    end_dark = [int(m.group(1)) for m in re.finditer(r'f\s*(\d+)\s.*all dark', r2.stdout)]
    if end_dark:
        last = min(n - 1, end_dark[0] + 1)
        say('  end: his coat fully dark from frame %d; LAST FRAME TO USE: %d (two black frames on this side; '
            'take 5 adds one or two)' % (end_dark[0], last))
    else:
        last = n - 1
        tail = r2.stdout.strip().splitlines()[-3:]
        say('  end: never fully dark; LAST FRAME TO USE: %d (all). Last frames: %s' % (last, ' | '.join(tail)))
    # the strip: take 3's last frames, then take 4's first
    if os.path.exists(a.prev):
        p_idx = list(range(a.prev_last - 9, a.prev_last + 1, 3))
        pf = frames_at(a.prev, p_idx)
        q_idx = [first, first + 1, first + 2] + [first + k for k in (4, 7, 10, 14, 20, 28)]
        qf = frames_at(draft, q_idx)
        ims = [label(cv2.resize(pf[k], (W // 3, H // 3)), 'T3 f%d' % k) for k in p_idx if k in pf]
        ims += [label(cv2.resize(qf[k], (W // 3, H // 3)), 'T4 f%d' % k) for k in q_idx if k in qf]
        cv2.imwrite(ck + 'join_strip.jpg', tile(ims, 4), [cv2.IMWRITE_JPEG_QUALITY, 88])
        say('  the cut as a strip: %sjoin_strip.jpg (Daniel should come out of the black on the left third, near x '
            '0.40, at take 3\'s size)' % ck)

    # 5. Anna
    say('\n5. ANNA (L08) over the opening:')
    x2, _ = sf.read(nomusic, always_2d=True)
    if x2.shape[1] == 1:
        x2 = np.repeat(x2, 2, 1)
    mono = x2.mean(1)
    cut_t = first / fps
    d9 = al0['L09']
    if d9['start'] is None:
        say('  Daniel\'s "All twelve days?" was NOT found in the take: Anna not laid; find his line by ear')
        on = None
    else:
        on = onset(mono, SR, d9['start'])
        say('  "All twelve days?": word time %.2f s, the voice starts at %.2f s of the take (frame %d); the cut is at '
            'frame %d = %.2f s, so there are %.2f s before he speaks' % (d9['start'], on, int(on * fps), first, cut_t,
                                                                         on - cut_t))
    y, src = anna_line(a.anna)
    L = len(y) / SR
    ref = None
    if al0['L10']['start'] is not None:
        ref = speech_rms(mono, SR, al0['L10']['start'], al0['L10']['end'])
        why = 'the take\'s own Anna (L10)'
    if ref is None and on is not None:
        r9 = speech_rms(mono, SR, on, d9['end'])
        ref = r9 * 10 ** (-3 / 20) if r9 else None
        why = 'Daniel\'s L09, 3 dB under'
    if ref is None:
        ref, why = 10 ** (-30 / 20), '-30 dBFS'
    g = ref / (speech_rms(y, SR, 0, L) or 1e-6)
    y = y * g
    out = x2.copy()
    placed = None
    if on is not None:
        start = on - a.gap - L
        if start >= cut_t + 0.04:
            s = int(start * SR)
            out[s:s + len(y)] += y[:, None][:len(out) - s]
            placed = (start, start + L)
            say('  she FITS: laid in from %.2f to %.2f s of the take (frame %d to %d), ending %.2f s before his line; '
                'level matched to %s' % (start, start + L, int(start * fps), int((start + L) * fps), a.gap, why))
        else:
            short = (cut_t + 0.04) - start
            say('  she does NOT fit: her line is %.2f s; from the cut (%.2f s) to his voice (%.2f s) there are %.2f s; '
                'with %.2f s before him she needs %.2f s: %.2f s short (%d frames)' % (
                    L, cut_t, on, on - cut_t, a.gap, L + a.gap + 0.04, short, int(np.ceil(short * fps))))
            gain0 = cut_t
            hold = max(0.0, short - gain0)
            say('  option 1, open earlier in the dark: start take 4 at frame 0 (gains %.2f s) and hold %.2f s (%d '
                'frames) of the wall\'s dark before it; she runs from the cut over the black, the trunk and his first '
                'steps, and ends %.2f s before "All twelve days?"' % (gain0, hold, int(np.ceil(hold * fps)), a.gap))
            nxt = al0['L10']['start']
            new9 = cut_t + 0.04 + L + a.gap
            d9len = (d9['end'] - on) + 0.15
            if nxt is not None:
                room = nxt - (new9 + d9len)
                say('  option 2, slide his line (his face is never seen, so his words need not sit on a frame): '
                    'Anna from %.2f to %.2f s, "All twelve days?" moved from %.2f to %.2f s; it would end %.2f s %s '
                    'Anna\'s "She\'s on three" (%.2f s)' % (cut_t + 0.04, cut_t + 0.04 + L, on, new9, abs(room),
                                                            'before' if room >= 0 else 'INTO', nxt))
                if room >= 0.25:
                    pv = x2.copy()
                    a9, b9 = int((on - 0.05) * SR), int((on + d9len) * SR)
                    piece = x2[a9:b9].copy()
                    f = int(0.02 * SR)
                    pv[a9:b9] = pv[a9:b9] * 0.0 + _quiet_bed(x2, a9, b9)
                    s = int((cut_t + 0.04) * SR)
                    pv[s:s + len(y)] += y[:, None][:len(pv) - s]
                    s9 = int((new9 - 0.05) * SR)
                    ramp = np.ones(len(piece))
                    ramp[:f] = np.linspace(0, 1, f)
                    ramp[-f:] = np.linspace(1, 0, f)
                    pv[s9:s9 + len(piece)] += (piece * ramp[:, None])[:len(pv) - s9]
                    sf.write(O + 'take%d_sound_option2.wav' % T, pv, SR, subtype='PCM_24')
                    say('  option 2 preview: %stake%d_sound_option2.wav (not the delivered sound)' % (O, T))
    sound = O + 'take%d_sound.wav' % T
    peak = np.abs(out).max()
    if peak > 0.97:
        out *= 0.97 / peak
    sf.write(sound, out, SR, subtype='PCM_24')
    say('  wrote %s (48 kHz stereo, take timeline): music out%s' % (
        sound, ', Anna laid in' if placed else ', Anna NOT laid in (see above)'))
    w = ck + 'sound_16k.wav'
    to16(sound, w)
    say('  hear.py on the delivered sound:')
    for line in hear(w, ck + 'hear_sound.txt').splitlines():
        say('    ' + line)
    if placed:
        hw = [t for t in words_timed(w) if placed[0] - 0.3 <= t[1] <= placed[1] + 0.2]
        heard = ' '.join(t[0] for t in hw)
        sc = difflib.SequenceMatcher(None, norm(L08), heard.split()).ratio()
        say('  Anna as heard there: "%s" (match %.2f)' % (heard, sc))

    # 6. the grade
    graded = O + 'TAKE%d_graded.mp4' % T
    if not a.skip_grade:
        say('\n6. GRADE:')
        tmp = ck + 'graded_tmp.mp4'
        r = subprocess.run([PY, 'tools/look_grade.py', nomark, tmp], capture_output=True, text=True, check=True)
        say('  ' + r.stdout.strip())
        run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', sound, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
             '-c:a', 'aac', '-b:a', '256k', '-shortest', graded])
        os.remove(tmp)
        say('  wrote %s (with take%d_sound.wav)' % (graded, T))

    entry = {'video': graded, 'sound': sound, 'first': first, 'last': last}
    say('\nCUT ENTRY (edit/cut_*.json):', json.dumps(entry))
    open(ck + 'intake_report.txt', 'w').write('\n'.join(REPORT) + '\n')
    json.dump({'entry': entry, 'words_raw': al0, 'words_nomusic': al1, 'protected': holes,
               'daniel_onset_s': on, 'anna': {'source': src, 'length_s': L, 'placed': placed}},
              open(ck + 'intake_report.json', 'w'), indent=1)
    print('report: %sintake_report.txt' % ck)


def _quiet_bed(x, a, b):
    """Room tone to fill where his line was lifted: the quietest half second just before it, looped."""
    seg_len = int(0.5 * SR)
    lo = max(0, a - int(2.0 * SR))
    best, bs = None, 1e9
    for s in range(lo, max(lo + 1, a - seg_len), int(0.1 * SR)):
        e = np.mean(x[s:s + seg_len] ** 2)
        if e < bs:
            bs, best = e, s
    bed = x[best:best + seg_len] if best is not None else np.zeros((seg_len, x.shape[1]))
    reps = int(np.ceil((b - a) / len(bed))) + 1
    return np.tile(bed, (reps, 1))[:b - a]


if __name__ == '__main__':
    main()
