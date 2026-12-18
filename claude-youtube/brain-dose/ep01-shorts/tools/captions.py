#!/usr/bin/env python3
"""Captions: the burned-in, word-by-word caption layer for the Brain Dose Shorts 01-08.

Run from ep01-shorts/ with python3 (Pillow + numpy + ffmpeg; no Chromium):

  python3 tools/captions.py plan   short01 [...]      chunks and timing table; writes out/shortNN.srt, .vtt (sentence cues, split
                                                      when over 84 characters or 6 s; two lines of 42 at most), _captions.json
  python3 tools/captions.py sheet  short01 [--preview] contact sheet of every chunk at its first full frame
                                                      (--preview composites over shortNN_part.mkv without encoding)
  python3 tools/captions.py board  OUT.jpg            style board: about four frames per Short, captions on the pictures
  python3 tools/captions.py render short01 [...]      captioned out/shortNN.mp4 (and short03_alt_score.mp4 for short03)
  python3 tools/captions.py check  short01 [...]      frame count, tags, audio md5, loudness, safe area, colours, sync

What it reads, per Short:
  shortNN/audio/vo/words.json    the per-word timing (t0, t1, line): the only clock the captions follow
  shortNN/design/captions.json   bands, per-segment placement (a band, a y, an x centre and max_w of its own, or hidden),
                                 display swaps, break overrides, subtitle break overrides (short04's segments also carry
                                 'from'/'to' word anchors; the tool reads only their resolved t0/t1)
  shortNN/design/cues.json       the frame count; for a Short with 'clear_at_cuts' (short04) also the cuts
  shortNN/out/shortNN_part.mkv   the director's lossless picture: the only video source, so H.264 is encoded once
  shortNN/out/shortNN_clean.mp4  the uncaptioned delivery: its AAC is stream-copied (never re-encoded); never written here
                                 (short03: short03_clean.mp4 carries Episode 01's music, the author's choice;
                                 short03_alt_score_clean.mp4 the code-score alternative)

The layer is drawn in Python and piped as raw RGBA into ffmpeg's overlay (no PNG dumps). The overlay is an 890 x 1260
canvas placed at (60, 240), so nothing the tool draws can land outside the text-safe box x 60-950, y 240-1500, or in
the button rail (x > 950). `check` still measures every rendered caption state against those limits, and `plan` moves a
segment as a whole by the least amount that keeps all its states inside them (so the canvas never clips a drawing).
"""
import json, math, os, re, subprocess, sys, hashlib, shutil, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # ep01-shorts/
BD = os.path.dirname(SH)                                                    # brain-dose/
SCRATCH = os.environ.get('CAPTIONS_TMP') or tempfile.gettempdir()
FPS, W, H = 24, 1080, 1920

# ------------------------------------------------------------------ the look (one style for all three Shorts)
STYLE = {
    'font': os.path.join(BD, 'kit', 'fonts', 'Lato-Black.woff2'),   # the channel's face (bible sheet 07: Lato), Black 900
    'size': 84,               # px at 1080 wide
    'stroke': 11,             # the ink outline, round joins (FreeType stroker)
    'word_gap': 28,           # px between words (a space plus room for two outlines)
    'line_h': 98,             # baseline to baseline when a chunk needs two lines
    'max_w': 860,             # widest line, outline included, at scale 1.0 (the pop's overshoot shrinks so it still fits x 60-950)
    'paper': (0xFA, 0xF6, 0xEC), 'ochre': (0xD8, 0xA8, 0x4E), 'ink': (0x1B, 0x18, 0x20),   # bible: paper, ochre, ink
    'shadow': {'dx': 0, 'dy': 7, 'blur': 7, 'alpha': 0.42},
    'pop': [0.85, 1.06],      # scale on the chunk's first two frames, then 1.0 (on ones)
    'cx': 505,                # centre x (x 60-950 is the text-safe box)
    'hold': 0.25,             # a caption clears this long after its last word when a long gap or the end follows
    'clear_gap': 0.6,         # gaps at least this long between words clear the caption
    'max_pause': 0.35,        # a chunk never runs across a pause longer than this
    'max_words': 3,
}
SAFE = {'x0': 60, 'x1': 950, 'y0': 240, 'y1': 1500, 'rail_x': 950, 'rail_y': 1000}
CANVAS = (SAFE['x0'], SAFE['y0'], SAFE['x1'], SAFE['y1'])                  # the overlay's box in the frame
BANNED = {'shoe yellow #F8CC00': (0xF8, 0xCC, 0x00), 'shoe shade #E0B000': (0xE0, 0xB0, 0x00), 'glow #86CFEA': (0x86, 0xCF, 0xEA),
          'glow pale #CDEFFA': (0xCD, 0xEF, 0xFA), 'lavender #B7A6E3': (0xB7, 0xA6, 0xE3), 'lavender pale #E4DCF6': (0xE4, 0xDC, 0xF6),
          'lavender deep #8F7CC2': (0x8F, 0x7C, 0xC2), 'kit lilac #B08FEA': (0xB0, 0x8F, 0xEA), 'kit lilac #9C8AB0': (0x9C, 0x8A, 0xB0)}

SHORTS = {
    'short01': {'clean': ['short01_clean.mp4'], 'out': ['short01.mp4']},
    'short02': {'clean': ['short02_clean.mp4'], 'out': ['short02.mp4']},
    'short03': {'clean': ['short03_clean.mp4', 'short03_alt_score_clean.mp4'], 'out': ['short03.mp4', 'short03_alt_score.mp4']},
    # short04 opts in to clear_at_cuts: a chunk whose words have all been spoken by a picture cut (design/cues.json "cuts")
    # clears on that cut instead of holding into the next shot, whose placement the director planned without it.
    # extra_segments: Captions' placement fixes, in captions.json's own shape (word anchors 'from'/'to', resolved here as
    # tools/retime.js does). One applies only while captions.json has no segment overlapping it, so it steps aside as soon
    # as the director's plan covers that span (requested in short04/design/REQUESTS.md).
    'short04': {'clean': ['short04_clean.mp4'], 'out': ['short04.mp4'], 'clear_at_cuts': True,
                'extra_segments': [
                    {'from': 'S4_8.conducted-0.05', 'to': 'S4_8.studies-0.02', 'band': 'lower', 'x': 630,
                     'why': "shot SETUP, the pan down (f880-f895): the participant rises through the band and her face "
                            "passes y 1260-1350 at x 230-305 on f892-f893, under 'conducted' at the default x 505; centred "
                            "on x 630 the chunk's ink spans x 316-942 (solid letters x 332-926), right of her face and "
                            "inside x 950; 'studies' returns to x 505 when the pan has landed"}]},
    # Shorts 05 and 06 (2026-12-16): as short04, clearing on the directors' cuts. Their narration keeps the script's
    # double quotes (“human.”, “I could do that”): unq() reads a word's punctuation inside a closing quote,
    # and a caption shows “human” without the stop (display). Words without quotes (all of 01-04) read as before
    # 'spell': the author's spelling for the captions and subtitles where the narration script spells a word otherwise
    # (2026-12-17: US 'labeled'; the voice says the same word either way)
    'short05': {'clean': ['short05_clean.mp4'], 'out': ['short05.mp4'], 'clear_at_cuts': True, 'spell': {'labelled': 'labeled'}},
    'short06': {'clean': ['short06_clean.mp4'], 'out': ['short06.mp4'], 'clear_at_cuts': True},
    # Shorts 07 and 08 (2026-12-18): as 05 and 06, clearing on the directors' cuts
    'short07': {'clean': ['short07_clean.mp4'], 'out': ['short07.mp4'], 'clear_at_cuts': True},
    'short08': {'clean': ['short08_clean.mp4'], 'out': ['short08.mp4'], 'clear_at_cuts': True,
                'extra_segments': [
                    {'from': 'S8_7.Three-0.05', 'to': 'S8_8.With-0.1', 'band': 'lower', 'y': 1290,
                     'why': "the study screen after the re-time (18 Dec 2026): the paying click's coin pile lands at y 1376-1410, "
                            "x 468-589, under the lower band (y 1460), and 'could earn money' / 'Each switch cost' hid it from "
                            "25.1 s to the chart cut, while the PDF's point is that the pile stays put through the switch. Raised "
                            "to y 1290 for the whole paragraph (Three rooms ... cost a click): the ink spans about y 1250-1365, "
                            "over the plain bottoms of the three doors (they end at y 1320; the symbols and the cursor are far "
                            "above), clear of the pile; back on the lower band with 'With fixed doors' on the chart"}]},
}
DELIVERY = ['-vf', None, '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16',      # = render_s02.js / render_s03.js
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-an', '-movflags', '+faststart']

# words that bind to what follows: a chunk should not end on one (strong) or would rather not (mild)
WEAK = {w: 2.5 for w in 'a an the to of in into for and or but by your my their his her its our as at on with from than if so when while'.split()}
WEAK.update({w: 1.5 for w in 'i you we they he she'.split()})
WEAK.update({w: 1.0 for w in 'is are was were be can will that more less some every another what how not just don\'t isn\'t make give take read move start ask stop pick choose looked'.split()})


def P(short, *a): return os.path.join(SH, short, *a)
def fr(t): return int(math.floor(t * FPS + 1e-6))                       # the frame that contains time t
def tc(f): s = f / FPS; return f'{int(s // 60):02d}:{s % 60:06.3f}'


# ------------------------------------------------------------------ words and chunks
def display(w):
    """Caption text for one spoken word: curly apostrophes, no trailing commas, stops, colons or dashes; '?' kept. A stop
    inside a closing quote goes too (\u201chuman.\u201d -> \u201chuman\u201d; Shorts 05-06)"""
    s = w.replace("'", '\u2019')
    s = re.sub(r'[,.;:!]+(\u201d)$', r'\1', s)
    return re.sub(r'[\s,.;:!\u2014\u2013-]+$', '', s)


def unq(w):
    """a word without its closing quote, so its punctuation reads (\u201chuman.\u201d ends a sentence); others unchanged"""
    return w.rstrip('\u201d')


def key(w): return f"{re.sub(r'[^A-Za-z0-9]', '', w['w'])}@{w['t0']:.2f}"


def respell(short, text):
    """the Short's caption spellings (SHORTS[short]['spell']) applied to whole words; other Shorts unchanged"""
    for a, b in SHORTS.get(short, {}).get('spell', {}).items():
        text = re.sub(rf'\b{a}\b', b, text); text = re.sub(rf'\b{a.capitalize()}\b', b.capitalize(), text)
    return text


def load(short):
    words = json.load(open(P(short, 'audio', 'vo', 'words.json')))
    for w in words: w['w'] = respell(short, w['w'])
    cfg = json.load(open(P(short, 'design', 'captions.json')))
    cues = json.load(open(P(short, 'design', 'cues.json')))
    frames = int(cues['frames'])
    for s in SHORTS.get(short, {}).get('extra_segments', []):              # opt-in placement fixes (short04)
        s = dict(s, t0=anchor(words, s['from']), t1=anchor(words, s['to']))
        if not any(o['t0'] < s['t1'] and s['t0'] < o['t1'] for o in cfg.get('segments', [])):
            cfg['segments'] = sorted(cfg.get('segments', []) + [s], key=lambda o: o['t0'])
    keys = {key(w): i for i, w in enumerate(words)}
    for k in list(cfg.get('display', {})) + cfg.get('break_after', []) + cfg.get('join_after', []):
        if k not in keys: sys.exit(f'{short}/design/captions.json names {k!r}, which is not a word in words.json')
    for i, w in enumerate(words):
        w['i'] = i; w['text'] = cfg.get('display', {}).get(key(w), display(w['w']))
        w['gap'] = (words[i + 1]['t0'] - w['t1']) if i + 1 < len(words) else 99
        w['f0'] = fr(w['t0'])
        seg = segment(cfg, w['t0'])
        w['band'] = seg.get('band', cfg.get('default', 'lower')); w['seg'] = seg
    return words, cfg, frames


def anchor(words, spec):
    """A word anchor LINE.word[#nth][.end][+/-s] -> seconds, exactly as short04/tools/retime.js resolves captions.json's."""
    m = re.match(r'^([A-Za-z0-9_]+)\.([^.#+\s]+?)(?:#(\d+))?(\.end)?([+-]\d*\.?\d+)?$', spec)
    if not m: sys.exit(f'bad word anchor {spec!r}')
    norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    hits = [w for w in words if w['line'] == m[1] and norm(w['w']) == norm(m[2])]
    if len(hits) < int(m[3] or 1): sys.exit(f'word anchor {spec!r}: no such word')
    w = hits[int(m[3] or 1) - 1]
    return round((w['t1'] if m[4] else w['t0']) + float(m[5] or 0), 3)


NOSEG = {}
def segment(cfg, t):
    for s in cfg.get('segments', []):
        if s['t0'] <= t < s['t1']: return s
    return NOSEG


_FONTS = {}
def font(size=None):
    size = size or STYLE['size']
    if size not in _FONTS: _FONTS[size] = ImageFont.truetype(STYLE['font'], size)
    return _FONTS[size]


def line_w(texts): return sum(font().getlength(t) for t in texts) + STYLE['word_gap'] * (len(texts) - 1) + 2 * STYLE['stroke']


def chunk_run(ws, cfg, end_t):
    """Split one run of words (same line, no pause over max_pause, one band) into chunks of 1-3 words by least cost."""
    n = len(ws); best = [0.0] + [math.inf] * n; back = [0] * (n + 1)
    brk = set(cfg.get('break_after', [])); join = set(cfg.get('join_after', []))
    for i in range(1, n + 1):
        for k in range(1, STYLE['max_words'] + 1):
            j = i - k
            if j < 0: break
            c = ws[j:i]; last = c[-1]
            if any(key(w) in brk for w in c[:-1]): continue                    # a forced break inside: not allowed
            if i < n and key(last) in join: continue                          # a forced join across this end
            if line_w([w['text'] for w in c]) > ws[0]['seg'].get('max_w', STYLE['max_w']) and k > 1: continue
            cost = 1.0 + {1: 1.2, 2: 0.2, 3: 0.0}[k] + (0.6 if k == 1 and len(last['text']) < 6 else 0)   # a short word alone flickers
            if any(re.search(r'[,.;:?!\u2014]$', unq(w['w'])) for w in c[:-1]): cost += 3.0     # break at punctuation
            if i < n and not re.search(r'[,.;:?!\u2014]$', unq(last['w'])): cost += WEAK.get(last['w'].lower().strip(',.?\u201c\u201d'), 0)
            vis = (ws[i]['t0'] if i < n else end_t) - c[0]['t0']
            if vis < 0.3: cost += 2.5
            elif vis < 0.5: cost += 0.8
            if c[-1]['t1'] - c[0]['t0'] > 1.8: cost += 1.0
            if best[j] + cost < best[i]: best[i] = best[j] + cost; back[i] = j
    out, i = [], n
    while i > 0: out.append(ws[back[i]:i]); i = back[i]
    return out[::-1]


def plan(short):
    words, cfg, frames = load(short)
    # runs: break at a new narration line, a pause over max_pause, a change of band, or a forced break
    runs, cur = [], []
    for w in words:
        if cur:
            p = cur[-1]
            if w['line'] != p['line'] or (w['t0'] - p['t1']) > STYLE['max_pause'] or w['band'] != p['band'] or w['seg'] is not p['seg']:
                runs.append(cur); cur = []
        cur.append(w)
    runs.append(cur)
    chunks = []
    for ri, r in enumerate(runs):
        end_t = r[-1]['t1'] + STYLE['hold']
        if ri + 1 < len(runs): end_t = min(end_t if r[-1]['gap'] >= STYLE['clear_gap'] else 99, runs[ri + 1][0]['t0'])
        for c in chunk_run(r, cfg, end_t):
            sg = c[0]['seg']
            chunks.append({'words': c, 'band': c[0]['band'], 'y': sg.get('y'), 'x': sg.get('x'), 'max_w': sg.get('max_w', STYLE['max_w']),
                           'why': sg.get('why', '')})
    # timing: on at the frame holding the first word's t0; off at the next chunk, or hold after the last word on a long gap
    for ch in chunks: ch['f0'] = ch['words'][0]['f0']
    cuts = sorted(c['frame'] for c in json.load(open(P(short, 'design', 'cues.json'))).get('cuts', [])) \
        if SHORTS.get(short, {}).get('clear_at_cuts') else []
    for k, ch in enumerate(chunks):
        ws = ch['words']
        nxt = chunks[k + 1]['f0'] if k + 1 < len(chunks) else frames
        if ws[-1]['gap'] >= STYLE['clear_gap'] or k + 1 == len(chunks):
            ch['f1'] = min(nxt, fr(ws[-1]['t1'] + STYLE['hold']) + 1)
        else:
            ch['f1'] = nxt
        for cf in cuts:                                                     # opt-in (SHORTS[...]['clear_at_cuts'])
            if ch['f0'] < cf < ch['f1'] and ws[-1]['t1'] <= cf / FPS: ch['f1'] = cf
        ch['text'] = ' '.join(w['text'] for w in ws)
        ch['lines'] = lines_for([w['text'] for w in ws], ch['max_w'])
        ch['key'] = (short, ch['f0'], ch['text'], ch['band'], ch['y'], ch['x'], tuple(map(tuple, ch['lines'])))   # tiles are cached by content
    vis = [c for c in chunks if c['band'] != 'hidden']
    p = {'short': short, 'frames': frames, 'chunks': chunks, 'visible': vis, 'words': words, 'cfg': cfg}
    # a segment whose states would draw past the safe box's top or bottom (descenders and their soft shadow under a low y;
    # the overlay canvas would clip them flat) moves as a whole by the least amount that keeps every state inside, pop
    # frames included: one shift per segment, so its line never jitters. (No state of Shorts 01-03 reaches the edge.)
    # Measured again after the move, and moved by what is still over (Short 06, 17 Dec 2026: the pop frames of a shifted
    # segment drew 1 px over the top edge, the scaled tile rounding differently at the new y). A segment that was inside
    # on the first pass is never moved, so Shorts 01-05 place exactly as before.
    for _ in range(3):
        shift = {}
        for n in range(frames):
            st = state(p, n)
            if st is None: continue
            bx = ink_box(*place(p, st)); sg = id(st[0]['words'][0]['seg']); lo, hi = shift.get(sg, (0, 0))
            shift[sg] = (max(lo, bx[3] - SAFE['y1']), max(hi, SAFE['y0'] - bx[1]))
        moved = False
        for ch in vis:
            lo, hi = shift.get(id(ch['words'][0]['seg']), (0, 0))
            if lo > 0 or hi > 0:
                ch['y'] = band_y(p, ch) - lo + hi; ch['y_shift'] = ch.get('y_shift', 0) + hi - lo; moved = True
                ch['key'] = ch['key'][:4] + (ch['y'],) + ch['key'][5:]
        if not moved: break
    return p


def lines_for(texts, max_w=STYLE['max_w']):
    if line_w(texts) <= max_w or len(texts) == 1: return [list(range(len(texts)))]
    best = None
    for s in range(1, len(texts)):
        a, b = line_w(texts[:s]), line_w(texts[s:])
        if best is None or max(a, b) < best[0]: best = (max(a, b), s)
    s = best[1]; return [list(range(s)), list(range(s, len(texts)))]


# ------------------------------------------------------------------ drawing one caption state
_TILES = {}
def tile(ch, active, scale=1.0):
    """RGBA tile of a chunk, the word `active` (index in the chunk) in ochre, drawn at `scale` (the pop frames are drawn,
    not resampled, so every pixel stays a mix of ink with paper or ochre). Returns (img, anchor x, anchor y)."""
    k = (ch['key'], active, scale)
    if k in _TILES: return _TILES[k]
    S, f = STYLE, font(STYLE['size'] * scale if scale != 1.0 else None)
    sw, gap, lh = S['stroke'] * scale, S['word_gap'] * scale, S['line_h'] * scale
    sh = {'dx': S['shadow']['dx'] * scale, 'dy': S['shadow']['dy'] * scale, 'blur': S['shadow']['blur'] * scale, 'alpha': S['shadow']['alpha']}
    texts = [w['text'] for w in ch['words']]
    widths = [f.getlength(t) for t in texts]
    asc = -f.getbbox('H', anchor='ls')[1]                                  # cap height above the baseline
    pad = int(math.ceil(sw + sh['blur'] * 3 + abs(sh['dy']) + 6))
    lws = [sum(widths[i] for i in ln) + gap * (len(ln) - 1) for ln in ch['lines']]
    tw = int(math.ceil(max(lws))) + 2 * pad; th = int(lh * (len(ch['lines']) - 1) + asc + 30 * scale) + 2 * pad
    stroke_m = Image.new('L', (tw, th)); fills = {c: Image.new('L', (tw, th)) for c in ('paper', 'ochre')}
    ds = ImageDraw.Draw(stroke_m); df = {c: ImageDraw.Draw(m) for c, m in fills.items()}
    base0 = pad + asc                                                       # the first line's baseline in the tile
    for li, ln in enumerate(ch['lines']):
        x = (tw - lws[li]) / 2; y = base0 + li * lh
        for i in ln:
            ds.text((x, y), texts[i], font=f, anchor='ls', fill=255, stroke_width=sw, stroke_fill=255)
            df['ochre' if i == active else 'paper'].text((x, y), texts[i], font=f, anchor='ls', fill=255)
            x += widths[i] + gap
    shadow = Image.new('L', (tw, th)); shadow.paste(stroke_m, (round(sh['dx']), round(sh['dy'])))
    shadow = shadow.filter(ImageFilter.GaussianBlur(sh['blur'])).point(lambda v: int(round(v * sh['alpha'])))
    img = Image.new('RGBA', (tw, th), S['ink'] + (0,))
    img = Image.alpha_composite(img, Image.merge('RGBA', [*(Image.new('L', (tw, th), c) for c in S['ink']), shadow]))
    img = Image.alpha_composite(img, Image.merge('RGBA', [*(Image.new('L', (tw, th), c) for c in S['ink']), stroke_m]))
    for c in ('paper', 'ochre'):
        img = Image.alpha_composite(img, Image.merge('RGBA', [*(Image.new('L', (tw, th), v) for v in S[c]), fills[c]]))
    # the anchor: the tile point that sits on the band's line centre (middle of the cap height of the band-side line)
    nl = len(ch['lines'])
    ay = base0 - asc / 2 + (lh * (nl - 1) if ch['band'] == 'lower' else 0)
    _TILES[k] = (img, tw / 2, ay)
    return _TILES[k]


def fit_scale(ch):
    """The largest scale at which the chunk (outline and shadow included) still fits the 890 px safe width."""
    img, ax, ay = tile(ch, 0); bb = img.getchannel('A').getbbox()
    half = max(ax - bb[0], bb[2] - ax)
    cx = ch.get('x') or STYLE['cx']
    return min((cx - SAFE['x0']) / half, (SAFE['x1'] - cx) / half) - 0.002


def band_y(p, ch):
    return ch['y'] if ch.get('y') else p['cfg']['bands'][ch['band']]


def state(p, n):
    """What the layer shows on frame n: (chunk, active word index, scale) or None."""
    for ch in p['visible']:
        if ch['f0'] <= n < ch['f1']:
            a = max(i for i, w in enumerate(ch['words']) if w['f0'] <= n or i == 0)
            k = n - ch['f0']; s = STYLE['pop'][k] if k < len(STYLE['pop']) else 1.0
            if s > 1.0: s = min(s, fit_scale(ch))
            return ch, a, s
    return None


def place(p, st):
    """The state's RGBA image and its top-left in frame coordinates (scaled about the anchor)."""
    ch, a, s = st
    img, ax, ay = tile(ch, a, s)
    return img, round((ch.get('x') or STYLE['cx']) - ax), round(band_y(p, ch) - ay)


def ink_box(img, x, y):
    """Bounding box (frame coords, inclusive-exclusive) of every pixel the state draws (alpha > 0)."""
    bb = img.getchannel('A').getbbox()
    return None if bb is None else (x + bb[0], y + bb[1], x + bb[2], y + bb[3])


def layer_frame(p, n, cache={}):
    """The overlay canvas (890 x 1260 RGBA bytes) for frame n."""
    st = state(p, n)
    cw, chh = CANVAS[2] - CANVAS[0], CANVAS[3] - CANVAS[1]
    if st is None: return None
    k = (st[0]['key'], st[1], st[2])
    if cache.get('k') == k: return cache['v']
    img, x, y = place(p, st)
    can = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); can.paste(img, (x - CANVAS[0], y - CANVAS[1]))
    cache['k'], cache['v'] = k, can.tobytes()
    return cache['v']


# ------------------------------------------------------------------ subtitles (for upload: sentences, split when long)
# A cue is a sentence of the narration, unless it runs over max_chars or max_s: then it splits at its best phrase
# boundaries (or where captions.json "subs": {"break_after": [...]} says). Every cue is one line, or two lines of about
# `line` characters (up to line_max, at a cost). The text is the narration exactly, on the narration's word times.
SUBS = {'max_chars': 84, 'max_s': 6.0, 'line': 42, 'line_max': 44, 'min_s': 1.2}
STARTS = set('and but or that because while when than as in to for with by so if'.split())   # good words to open a cue or line
PARTICLES = set('away down up out off back'.split())                                          # never strand one from its verb


def wjoin(ws):
    """The narration text of a run of words (no space after an em dash; apostrophes typographic)."""
    txt = ''
    for w in ws: txt += (w['w'] if not txt or txt.endswith('\u2014') else ' ' + w['w'])
    return txt.replace("'", '\u2019')


def bare(w): return w['w'].lower().strip(',.?!;:\u2014\u201c\u201d')


def brk_cost(a, b):
    """How poor a cue or line break between words a and b is: 0 after punctuation, more after a word that binds forward."""
    if re.search(r'[,;:?!\u2014]$', unq(a['w'])): return 0.0
    c = 1.0 + WEAK.get(bare(a), 0) + (1.5 if bare(b) in PARTICLES else 0)
    return c - (0.6 if bare(b) in STARTS else 0)


def wrap(ws, line):
    """The best layout of a cue's words on one line, or on two lines of about `line` characters: (cost, [line words, ...])."""
    over = lambda n: 0.0 if n <= line else (0.5 * (n - line) if n <= SUBS['line_max'] else math.inf)
    if len(wjoin(ws)) <= line: return 0.0, [ws]
    best = None
    for i in range(1, len(ws)):
        a, b = wjoin(ws[:i]), wjoin(ws[i:])
        c = brk_cost(ws[i - 1], ws[i]) + abs(len(a) - len(b)) / 30 + over(len(a)) + over(len(b))
        if c < math.inf and (best is None or c < best[0]): best = (c, [ws[:i], ws[i:]])
    return best


def split_sentence(ws, line):
    """Least-cost split of one sentence into cues that each fit max_chars, max_s and two lines (None if none fits)."""
    n = len(ws); best = [0.0] + [math.inf] * n; back = [None] * (n + 1)
    for j in range(1, n + 1):
        for i in range(j):
            if best[i] == math.inf: continue
            c = ws[i:j]; dur = c[-1]['t1'] + STYLE['hold'] - c[0]['t0']
            if len(wjoin(c)) > SUBS['max_chars'] or dur > SUBS['max_s']: continue
            wr = wrap(c, line)
            if wr is None: continue
            cost = 4.0 + wr[0] + (1.5 * brk_cost(ws[j - 1], ws[j]) if j < n else 0) + (1.5 if dur < SUBS['min_s'] else 0)
            if best[i] + cost < best[j]: best[j] = best[i] + cost; back[j] = (i, wr[1])
    if best[n] == math.inf: return None
    out, j = [], n
    while j > 0: i, lines = back[j]; out.append(lines); j = i
    return out[::-1]


def sentences(p):
    """The subtitle cues: [(t0, t1, [line text, ...], [words])], on the narration's word times."""
    forced = set(p['cfg'].get('subs', {}).get('break_after', []))
    keys = {key(w) for w in p['words']}
    for k in forced:
        if k not in keys: sys.exit(f'{p["short"]}/design/captions.json subs.break_after names {k!r}, which is not a word in words.json')
    sents, cur = [], []
    for w in p['words']:
        cur.append(w)
        if re.search(r'[.?!]$', unq(w['w'])) or key(w) in forced: sents.append(cur); cur = []
    if cur: sents.append(cur)
    cues = []
    for s in sents:
        for line in (SUBS['line'], SUBS['line'] + 4, SUBS['line'] + 8):     # "about 42": relax only if nothing fits at all
            parts = split_sentence(s, line)
            if parts: break
        assert parts, f'{p["short"]}: no subtitle layout fits: {wjoin(s)}'
        cues += parts
    res = []
    for k, lines in enumerate(cues):
        ws = [w for ln in lines for w in ln]
        t0 = ws[0]['t0']; t1 = ws[-1]['t1'] + STYLE['hold']
        if k + 1 < len(cues): t1 = min(t1, cues[k + 1][0][0]['t0'] - 0.001)
        res.append((t0, min(t1, p['frames'] / FPS), [wjoin(ln) for ln in lines], ws))
    return res


def write_subs(p):
    short = p['short']; subs = sentences(p)
    # the cues must join back into the narration lines' text exactly (apostrophes made typographic)
    lines = json.load(open(P(short, 'audio', 'vo', 'lines.json')))['lines']
    script = respell(short, ' '.join(l['text'] for l in lines)).replace("'", '\u2019')
    joined = wjoin([w for s in subs for w in s[3]])
    assert joined == script, f'{short}: subtitle text differs from lines.json\n{joined}\n{script}'
    for a, b, ls, ws in subs:
        assert len(ls) <= 2 and len(' '.join(ls)) <= SUBS['max_chars'] + 1 and max(map(len, ls)) <= SUBS['line_max'] \
            and ws[-1]['t1'] + STYLE['hold'] - ws[0]['t0'] <= SUBS['max_s'] + 1e-6, ls
    def ts(t, sep): ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}'
    body = lambda ls: '\n'.join(ls)
    srt = ''.join(f'{i + 1}\n{ts(a, ",")} --> {ts(b, ",")}\n{body(ls)}\n\n' for i, (a, b, ls, _) in enumerate(subs))
    vtt = 'WEBVTT\n\n' + ''.join(f'{ts(a, ".")} --> {ts(b, ".")}\n{body(ls)}\n\n' for a, b, ls, _ in subs)
    for ext, s in (('srt', srt), ('vtt', vtt)):
        open(P(short, 'out', f'{short}.{ext}'), 'w', encoding='utf-8').write(s)
    return subs


def cmd_plan(shorts):
    for short in shorts:
        p = plan(short)
        print(f'== {short}: {len(p["words"])} words, {len(p["chunks"])} chunks ({len(p["visible"])} shown), {p["frames"]} frames')
        for c in p['chunks']:
            ws = c['words']; dur = (c['f1'] - c['f0']) / FPS
            lines = ' / '.join(' '.join(ws[i]['text'] for i in ln) for ln in c['lines'])
            print(f"  f{c['f0']:4d}-{c['f1']:4d} {tc(c['f0'])} {dur:4.2f}s {c['band']:6s} {lines}")
        subs = write_subs(p)
        print(f'  subtitles: {len(subs)} cues -> {short}/out/{short}.srt, .vtt')
        for a, b, ls, ws in subs:
            print(f'    {a:6.2f}-{b:6.2f} {b - a:4.2f}s {len(" ".join(ls)):3d}c  ' + ' | '.join(ls))
        dump = [{'text': c['text'], 'band': c['band'], 'f0': c['f0'], 'f1': c['f1'], 't0': round(c['f0'] / FPS, 3),
                 'words': [{'text': w['text'], 'f0': w['f0'], 't0': w['t0']} for w in c['words']]} for c in p['chunks']]
        json.dump({'short': short, 'style': {k: v for k, v in STYLE.items() if k != 'font'}, 'chunks': dump},
                  open(P(short, 'out', f'{short}_captions.json'), 'w'), indent=1)


# ------------------------------------------------------------------ frames from a video
def frames_of(src, want, scale=1.0):
    """Yield (n, PIL RGB image) for the wanted frame numbers, decoding the file once."""
    want = sorted(set(want)); i = 0
    w2, h2 = int(W * scale), int(H * scale)
    vf = ['-vf', f'scale={w2}:{h2}:flags=area'] if scale != 1.0 else []
    pr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, *vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = 0; sz = w2 * h2 * 3
    while i < len(want):
        b = pr.stdout.read(sz)
        if len(b) < sz: break
        if n == want[i]: yield n, Image.frombuffer('RGB', (w2, h2), b).copy(); i += 1
        n += 1
    pr.kill(); pr.wait()


def composite(p, n, img):
    st = state(p, n)
    if st is None: return img
    lay, x, y = place(p, st)
    out = img.convert('RGBA'); out.alpha_composite(lay, (x, y)); return out.convert('RGB')


# ------------------------------------------------------------------ contact sheet and board
def _font_ui(size): return ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', size)


def cmd_sheet(short, preview=False, src=None, out=None, scale=0.25, cols=8):
    p = plan(short)
    src = src or (P(short, 'out', f'{short}_part.mkv') if preview else P(short, 'out', f'{short}.mp4'))
    out = out or P(short, 'out', f'{short}_captions_sheet{"_preview" if preview else ""}.jpg')
    items = []                                                              # (frame, chunk)
    for c in p['visible']: items.append((min(c['f0'] + len(STYLE['pop']), c['f1'] - 1), c))
    cw, chh = int(W * scale), int(H * scale); lab = 46
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, 70 + rows * (chh + lab)), (24, 22, 28))
    d = ImageDraw.Draw(sheet); f1, f2 = _font_ui(22), _font_ui(15)
    d.text((10, 10), f'{short}: every caption chunk at its first full frame ({"preview over the lossless picture" if preview else os.path.basename(src)}); '
                     f'magenta = text-safe box x 60-950, y 240-1500; red = button rail', fill=(240, 240, 240), font=f1)
    got = dict(frames_of(src, [f for f, _ in items]))
    for k, (f, c) in enumerate(items):
        im = got[f]
        if preview: im = composite(p, f, im)
        dd = ImageDraw.Draw(im)
        dd.rectangle([SAFE['x0'], SAFE['y0'], SAFE['x1'], SAFE['y1']], outline=(255, 0, 255), width=4)
        dd.rectangle([SAFE['rail_x'], SAFE['rail_y'], W - 1, H - 421], outline=(255, 40, 40), width=4)
        im = im.resize((cw, chh), Image.LANCZOS)
        x, y = (k % cols) * cw, 70 + (k // cols) * (chh + lab)
        sheet.paste(im, (x, y))
        d.text((x + 6, y + chh + 3), f'{k + 1:02d} {tc(f)} f{f} {c["band"]}', fill=(255, 220, 120), font=f2)
        d.text((x + 6, y + chh + 22), c['text'][:34], fill=(235, 235, 235), font=f2)
    sheet.save(out, quality=86); print('sheet', os.path.relpath(out, SH), sheet.size, len(items), 'chunks')
    return out


BOARD = {   # frames for the style board: (seconds, note); the last of each row is the busy one
    'short01': [(1.0, 'the opening line, under the guard\'s face'), (12.1, 'source card up top, caption low'),
                (36.6, 'lacing: upper band, hands and shoes clear'), (24.65, 'busy: two cards up, the guard\'s deck')],
    'short02': [(0.8, 'the opening line over the crowded month'), (16.6, 'the board: source card, tiny Sam left'),
                (33.3, 'card shot: upper band over the cloud'), (49.6, 'busy: the catch, the knees give; upper band')],
    'short03': [(1.0, 'the stare: under the eyes'), (15.8, 'examiner: source card and tag up top'),
                (24.4, 'busy: gaze screen, Sam\'s face lower left'), (34.9, 'office: under the board, clerks low')],
}


def cmd_board(out, shorts=('short01', 'short02', 'short03')):
    sc = 0.42; cw, chh = int(W * sc), int(H * sc); lab = 40; zoom_w = 720
    rows = []
    for short in shorts:
        p = plan(short); want = [fr(t) for t, _ in BOARD[short]]
        c0 = state(p, want[0])[0]; pops = [c0['f0'] + k for k in range(len(STYLE['pop']) + 1)]
        got = dict(frames_of(P(short, 'out', f'{short}_part.mkv'), want + pops))
        cells = [(composite(p, f, got[f]), f, note, state(p, f)) for (t, note), f in zip(BOARD[short], want)]
        popc = [(composite(p, f, got[f]), f, state(p, f)) for f in pops]
        rows.append((short, p, cells, popc))
    width = 4 * (cw + 10) + zoom_w + 40
    hdr = 160; rh = chh + lab + 56
    board = Image.new('RGB', (width, hdr + len(rows) * rh), (24, 22, 28))
    d = ImageDraw.Draw(board)
    S = STYLE
    d.text((20, 16), 'Brain Dose Shorts 01-03: caption style board (captions over the current pictures)', fill=(250, 246, 236), font=_font_ui(34))
    d.text((20, 66), f'Lato Black {S["size"]} px (the channel\'s face), sentence case; words paper #FAF6EC, the spoken word ochre #D8A84E; ink #1B1820 outline {S["stroke"]} px, '
                     f'round joins; soft ink shadow {S["shadow"]["dy"]} px down, blur {S["shadow"]["blur"]}, {int(S["shadow"]["alpha"] * 100)} %.', fill=(225, 225, 225), font=_font_ui(20))
    d.text((20, 96), f'1-3 words a chunk, one line, centred on x {S["cx"]}; pop in over 3 frames ({S["pop"][0]}, {S["pop"][1]}, 1.0); the spoken word turns ochre on the frame holding its t0. '
                     f'Bands: lower (centre y 1395), upper (y 390-450).', fill=(225, 225, 225), font=_font_ui(20))
    d.text((20, 126), 'Magenta: text-safe box x 60-950, y 240-1500. Red: button rail. Right: the first caption of each row at 100 %, and its pop (frames 1-3, then the hold).',
           fill=(225, 225, 225), font=_font_ui(20))
    zx = 20 + 4 * (cw + 10) + 10
    for r, (short, p, cells, popc) in enumerate(rows):
        y = hdr + r * rh
        d.text((20, y + 4), short, fill=(255, 220, 120), font=_font_ui(26))
        for k, (im, f, note, st) in enumerate(cells):
            g = im.copy(); dd = ImageDraw.Draw(g)
            dd.rectangle([SAFE['x0'], SAFE['y0'], SAFE['x1'], SAFE['y1']], outline=(255, 0, 255), width=3)
            dd.rectangle([SAFE['rail_x'], SAFE['rail_y'], W - 1, H - 421], outline=(255, 40, 40), width=3)
            x = 20 + k * (cw + 10)
            board.paste(g.resize((cw, chh), Image.LANCZOS), (x, y + 40))
            d.text((x, y + 44 + chh), f'{tc(f)} f{f}', fill=(255, 220, 120), font=_font_ui(15))
            d.text((x, y + 62 + chh), note, fill=(230, 230, 230), font=_font_ui(15))
        im, f, note, st = cells[0]
        img, x0, y0 = place(p, st); bx = ink_box(img, x0, y0)
        cx0 = min(W - zoom_w, max(0, (bx[0] + bx[2]) // 2 - zoom_w // 2)); cy0 = max(0, (bx[1] + bx[3]) // 2 - 130)
        board.paste(im.crop((cx0, cy0, cx0 + zoom_w, cy0 + 260)), (zx, y + 40))
        d.text((zx, y + 304), f'100 %: "{st[0]["text"]}", {tc(f)} f{f}', fill=(230, 230, 230), font=_font_ui(15))
        pw = zoom_w // len(popc)
        for k, (pim, pf, pst) in enumerate(popc):
            c = pim.crop((cx0, cy0, cx0 + zoom_w, cy0 + 260)).resize((pw - 6, int(260 * (pw - 6) / zoom_w)), Image.LANCZOS)
            board.paste(c, (zx + k * pw, y + 330))
            d.text((zx + k * pw, y + 334 + c.height), f'f{pf} x{pst[2]:.2f}', fill=(230, 230, 230), font=_font_ui(14))
    board.save(out, quality=88); print('board', out, board.size)


# ------------------------------------------------------------------ render
def md5_stream(f, sel):
    return subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-map', f'0:{sel}:0', '-c', 'copy', '-f', 'md5', '-'],
                          capture_output=True, text=True, check=True).stdout.strip()


def cmd_render(short):
    p = plan(short); write_subs(p)
    out_dir = P(short, 'out'); part = os.path.join(out_dir, f'{short}_part.mkv')
    cleans = [os.path.join(out_dir, c) for c in SHORTS[short]['clean']]
    for c in cleans:
        if not os.path.exists(c): sys.exit(f'missing {os.path.relpath(c, SH)}: the uncaptioned delivery must be kept as the clean file first')
    nf = p['frames']
    tmp = os.path.join(SCRATCH, f'{short}_captioned_picture.mp4')
    vf = (f'[0:v]settb=1/{FPS},setpts=N[m];[1:v]settb=1/{FPS},setpts=N[o];'
          f'[m][o]overlay=x={CANVAS[0]}:y={CANVAS[1]}:format=gbrp:alpha=straight:eof_action=pass:repeatlast=0,'
          f'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]')
    enc = [a for a in DELIVERY if a is not None]
    enc = enc[enc.index('-c:v'):]
    cw, chh = CANVAS[2] - CANVAS[0], CANVAS[3] - CANVAS[1]
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', part, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{cw}x{chh}', '-framerate', str(FPS), '-i', '-',
           '-filter_complex', vf, '-map', '[v]', '-frames:v', str(nf), *enc, tmp]
    print('render', short, nf, 'frames ->', tmp, flush=True)
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    empty = bytes(cw * chh * 4)
    for n in range(nf):
        b = layer_frame(p, n)
        pr.stdin.write(b if b is not None else empty)
    pr.stdin.close()
    if pr.wait(): sys.exit('ffmpeg failed')
    for c, o in zip(cleans, SHORTS[short]['out']):
        dst = os.path.join(out_dir, o); t2 = dst[:-4] + '.mux_tmp.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', tmp, '-i', c, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                        '-movflags', '+faststart', t2], check=True)
        assert md5_stream(t2, 'a') == md5_stream(c, 'a'), 'audio stream changed in the mux'
        assert md5_stream(t2, 'v') == md5_stream(tmp, 'v'), 'video stream changed in the mux'
        os.replace(t2, dst); print('  wrote', os.path.relpath(dst, SH), 'video from', os.path.basename(part), '+ AAC copied from', os.path.basename(c))
    os.remove(tmp)


# ------------------------------------------------------------------ checks
def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries',
                        'stream=index,codec_type,codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_read_packets,duration,'
                        'color_space,color_primaries,color_transfer,color_range,sample_rate,channels:format=duration',
                        '-of', 'json', f], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def loudness(f):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', f, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind('Summary:'):]
    i = float(re.search(r'I:\s+(-?[\d.]+) LUFS', tail).group(1)); tp = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail).group(1))
    return i, tp


def layer_checks(p):
    """Every distinct caption state: its drawn box inside the safe area, and only paper/ochre/ink (and their mixes)."""
    seen = {}; boxes = []; bad = []
    pal = np.array([STYLE['paper'], STYLE['ochre']], float); ink = np.array(STYLE['ink'], float)
    worst = {k: 1e9 for k in BANNED}; off_family = 0; npx = 0
    for n in range(p['frames']):
        st = state(p, n)
        if st is None: continue
        k = (st[0]['key'], st[1], st[2])
        if k in seen: continue
        img, x, y = place(p, st); bx = ink_box(img, x, y); seen[k] = bx; boxes.append((n, st[0]['text'], bx))
        if bx[0] < SAFE['x0'] or bx[2] > SAFE['x1'] or bx[1] < SAFE['y0'] or bx[3] > SAFE['y1'] or (bx[2] > SAFE['rail_x'] and bx[3] > SAFE['rail_y']):
            bad.append((n, st[0]['text'], bx))
        a = np.asarray(img, float); m = a[..., 3] > 0; c = a[..., :3][m]; npx += len(c)
        for name, col in BANNED.items(): worst[name] = min(worst[name], float(np.sqrt(((c - np.array(col)) ** 2).sum(1)).min()))
        # distance of each colour to the segments ink-paper and ink-ochre (antialiasing makes only these mixes)
        dmin = np.full(len(c), 1e9)
        for q in pal:
            v = q - ink; t = np.clip(((c - ink) @ v) / (v @ v), 0, 1)
            dmin = np.minimum(dmin, np.sqrt(((c - (ink + t[:, None] * v)) ** 2).sum(1)))
        off_family += int((dmin > 3.0).sum())
    ext = (min(b[2][0] for b in boxes), min(b[2][1] for b in boxes), max(b[2][2] for b in boxes), max(b[2][3] for b in boxes)) if boxes else None
    return {'states': len(seen), 'extent': ext, 'outside': bad, 'banned_min_rgb_distance': {k: round(v, 1) for k, v in worst.items()},
            'pixels': npx, 'pixels_off_paper_ochre_ink_mixes': off_family}


def sync_check(p, out_mp4, clean_mp4):
    """Decode the captioned file, the lossless picture and the uncaptioned delivery side by side. The uncaptioned file is the
    baseline: H.264 itself moves some thin line-art pixels past the threshold, so a caption counts as present where the
    captioned file differs from the lossless picture by clearly more than the uncaptioned delivery does. It must be present
    on exactly the planned frames, and outside the safe box the captioned file may differ no more than the baseline does."""
    sc = 0.25; w2, h2 = int(W * sc), int(H * sc); sz = w2 * h2 * 3
    dec = lambda f: subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-vf', f'scale={w2}:{h2}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    a, b, c = dec(out_mp4), dec(P(p['short'], 'out', f'{p["short"]}_part.mkv')), dec(clean_mp4)
    miss = []; n = 0; outside = [0, 0]; margin = 150; low = 10 ** 9
    y0, y1, x0, x1 = int(SAFE['y0'] * sc), int(SAFE['y1'] * sc), int(SAFE['x0'] * sc), int(SAFE['x1'] * sc)
    img = lambda buf: np.frombuffer(buf, np.uint8).reshape(h2, w2, 3).astype(int)
    while True:
        ba, bb, bc = a.stdout.read(sz), b.stdout.read(sz), c.stdout.read(sz)
        if len(ba) < sz or len(bb) < sz or len(bc) < sz: break
        ref = img(bb); da = np.abs(img(ba) - ref).max(2) > 48; dc = np.abs(img(bc) - ref).max(2) > 48
        ins = [int(d[y0:y1, x0:x1].sum()) for d in (da, dc)]
        for k, d in enumerate((da, dc)): outside[k] = max(outside[k], int(d.sum()) - ins[k])
        has = ins[0] - ins[1] > margin; want = state(p, n) is not None
        if want: low = min(low, ins[0] - ins[1])
        if has != want: miss.append(n)
        n += 1
    for pr in (a, b, c): pr.kill(); pr.wait()
    return {'frames_compared': n, 'frames_where_presence_differs_from_plan': miss[:20], 'count': len(miss),
            'weakest_caption_frame_px_over_baseline': low, 'margin_px': margin,
            'max_changed_px_outside_safe_box_at_quarter_scale': outside[0], 'same_for_uncaptioned_delivery': outside[1]}


def cmd_check(short):
    p = plan(short); res = {'short': short}
    lc = layer_checks(p); res['layer'] = lc
    print(f'== {short}: {lc["states"]} caption states; drawn extent x {lc["extent"][0]}-{lc["extent"][2]}, y {lc["extent"][1]}-{lc["extent"][3]}; '
          f'outside safe area: {len(lc["outside"])}; colours off the paper/ochre/ink mixes: {lc["pixels_off_paper_ochre_ink_mixes"]} of {lc["pixels"]} px')
    print('   nearest any caption pixel comes to a banned colour (RGB distance):', lc['banned_min_rgb_distance'])
    pic = probe(P(short, 'out', f'{short}_part.mkv'))
    for c, o in zip(SHORTS[short]['clean'], SHORTS[short]['out']):
        f, cf = P(short, 'out', o), P(short, 'out', c)
        pr = probe(f); v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]; au = [s for s in pr['streams'] if s['codec_type'] == 'audio'][0]
        cv = [s for s in probe(cf)['streams'] if s['codec_type'] == 'video'][0]
        r = {'file': o, 'frames': int(v['nb_read_packets']), 'want_frames': p['frames'], 'video_s': float(v['duration']), 'clean_video_s': float(cv['duration']),
             'format_s': float(pr['format']['duration']), 'codec': f"{v['codec_name']} {v['profile']} {v['pix_fmt']} {v['width']}x{v['height']} {v['r_frame_rate']}",
             'tags': f"{v.get('color_space')}/{v.get('color_primaries')}/{v.get('color_transfer')}/{v.get('color_range')}",
             'audio': f"{au['codec_name']} {au['sample_rate']} Hz {au['channels']} ch {float(au['duration']):.3f} s"}
        r['audio_md5'] = md5_stream(f, 'a'); r['clean_audio_md5'] = md5_stream(cf, 'a'); r['audio_identical'] = r['audio_md5'] == r['clean_audio_md5']
        r['loudness'] = loudness(f); r['clean_loudness'] = loudness(cf)
        ok = (r['frames'] == p['frames'] and abs(r['video_s'] - p['frames'] / FPS) < 1e-3 and r['tags'] == 'bt709/bt709/bt709/tv'
              and r['codec'].startswith('h264 High yuv420p 1080x1920 24/1') and r['audio_identical'] and r['loudness'] == r['clean_loudness']
              and r['loudness'][1] <= -2.0 and abs(r['loudness'][0] + 14.0) <= 0.05)
        r['ok'] = ok; res.setdefault('files', []).append(r)
        print(f"   {o}: {r['frames']}/{p['frames']} frames, {r['video_s']:.3f} s (clean {r['clean_video_s']:.3f}); {r['codec']}; {r['tags']}; {r['audio']}")
        print(f"      audio {r['audio_md5']} == clean {r['audio_identical']}; {r['loudness'][0]} LUFS, {r['loudness'][1]} dBTP (clean {r['clean_loudness']}) -> {'OK' if ok else 'FAIL'}")
    for c, o in zip(SHORTS[short]['clean'], SHORTS[short]['out']):
        sc = sync_check(p, P(short, 'out', o), P(short, 'out', c)); res.setdefault('sync', {})[o] = sc
        print(f"   sync {o}: {sc['frames_compared']} frames against the lossless picture (baseline {c}); caption presence differs from the plan on "
              f"{sc['count']} {sc['frames_where_presence_differs_from_plan']}; weakest caption frame {sc['weakest_caption_frame_px_over_baseline']} px "
              f"over the baseline (margin {sc['margin_px']}); changed px outside the safe box {sc['max_changed_px_outside_safe_box_at_quarter_scale']} "
              f"(uncaptioned delivery: {sc['same_for_uncaptioned_delivery']})")
    json.dump(res, open(P(short, 'out', f'{short}_captions_check.json'), 'w'), indent=1, default=str)
    return res


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    cmd, rest = a[0], [x for x in a[1:] if not x.startswith('--')]
    if cmd == 'plan': cmd_plan(rest or list(SHORTS))
    elif cmd == 'sheet':
        for s in rest or list(SHORTS): cmd_sheet(s, preview='--preview' in a)
    elif cmd == 'board': cmd_board(rest[0] if rest else os.path.join(SCRATCH, 'captions_board.jpg'))
    elif cmd == 'render':
        for s in rest or list(SHORTS): cmd_render(s)
    elif cmd == 'check':
        for s in rest or list(SHORTS): cmd_check(s)
    else: sys.exit(__doc__)
