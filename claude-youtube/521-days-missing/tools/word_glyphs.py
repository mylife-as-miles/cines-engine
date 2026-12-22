"""Outlines for the words that stand in the film's places: every letter, digit and mark a title may need.

Archivo (SIL Open Font License 1.1, gfx/fonts/archivo/OFL.txt) at weight 800, width 84, the same as the letters in
scenes/stages/house_exterior_word.py; overlaps joined, curves flattened; unit: the capital's height. Kerning is read from
the font for the words listed below. Writes scenes/stages/word_glyphs.json, used by scenes/stages/words.py.

    python tools/word_glyphs.py            # needs fontTools, skia-python and uharfbuzz (the graphics environment)
"""
import json
import string
import sys
from pathlib import Path

import skia
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
FONT = str(ROOT / "gfx/fonts/archivo/Archivo[wdth,wght].ttf")
OUT = ROOT / "scenes/stages/word_glyphs.json"
AXES, CAP, EM = {"wght": 800, "wdth": 84}, 686.0, 1000
CHARS = string.ascii_uppercase + string.ascii_lowercase + string.digits + ",.:;-'’"
WORDS = ["GOODNIGHT", "MAY 29, 2025", "UTAH", "NOVEMBER 1, 2026", "NOVEMBER 10, 2026", "NOVEMBER FIRST", "THE ARTICLES", "OCTOBER 2026",
         "ONTARIO, OREGON", "9:44 PM", "10:37 PM", "Indicted on one count:", "transportation of a minor", "with intent to engage in",
         "criminal sexual activity", "TAVAYATYTOLTLYPAFAWA"]


def outlines():
    """The font fixed at one weight and width; {character: (advance, skia path in font units, y up)}."""
    t = instantiateVariableFont(TTFont(FONT), AXES); gs, cm = t.getGlyphSet(), t.getBestCmap(); out = {}
    class Pen(BasePen):
        def _moveTo(s, p): s.path.moveTo(*p)
        def _lineTo(s, p): s.path.lineTo(*p)
        def _qCurveToOne(s, a, b): s.path.quadTo(*a, *b)
        def _curveToOne(s, a, b, c): s.path.cubicTo(*a, *b, *c)
        def _closePath(s): s.path.close()
    for ch in CHARS:
        pen = Pen(gs); pen.path = skia.Path(); gs[cm[ord(ch)]].draw(pen); out[ch] = gs[cm[ord(ch)]].width, skia.Simplify(pen.path)
    return out


def flat(path, steps=9):
    """Contours as polygons, y up, in capital heights. A curve gets as many points as its bend needs."""
    out, cur = [], []
    def curve(p, w=1.0):
        a, b, c = [(q.x(), q.y()) for q in p[:3]]
        bend = abs((a[0] - 2 * b[0] + c[0])) + abs((a[1] - 2 * b[1] + c[1]))
        n = max(2, min(steps, int(round((bend / CAP / .008) ** .5))))
        for i in range(1, n + 1):
            t = i / n; k = (1 - t) ** 2, 2 * w * t * (1 - t), t * t; s = sum(k)
            cur.append(((k[0] * a[0] + k[1] * b[0] + k[2] * c[0]) / s, (k[0] * a[1] + k[1] * b[1] + k[2] * c[1]) / s))
    it = skia.Path.Iter(path, True)
    while True:
        v, p = it.next()
        if v == skia.Path.kDone_Verb: break
        if v == skia.Path.kMove_Verb: cur = [(p[0].x(), p[0].y())]
        elif v == skia.Path.kLine_Verb: cur.append((p[1].x(), p[1].y()))
        elif v == skia.Path.kQuad_Verb: curve(p)
        elif v == skia.Path.kConic_Verb: curve(p, it.conicWeight())
        elif v == skia.Path.kClose_Verb and len(cur) > 2:
            q = [(round(x / CAP, 4), round(y / CAP, 4)) for x, y in cur]; r = []
            for a in q:
                if not r or abs(a[0] - r[-1][0]) + abs(a[1] - r[-1][1]) > 1e-3: r.append(a)
            if abs(r[0][0] - r[-1][0]) + abs(r[0][1] - r[-1][1]) < 1e-3: r.pop()
            out.append(r)
    return out


def kerning():
    face = hb.Face(hb.Blob.from_file_path(FONT)); f = hb.Font(face); f.set_variations(AXES); f.scale = (EM, EM); k = {}
    for w in WORDS:
        w = w.replace(" ", "\n"); got = []
        for on in (True, False):
            b = hb.Buffer(); b.add_str(w); b.guess_segment_properties(); hb.shape(f, b, {"kern": on, "liga": False}); got.append([p.x_advance for p in b.glyph_positions])
        for i, (a, c) in enumerate(zip(*got)):
            if abs(a - c) > 2 and "\n" not in w[i:i + 2]: k[w[i:i + 2]] = round((a - c) / CAP, 3)
    return k


if __name__ == "__main__":
    G = {ch: [round(a / CAP, 4), flat(p)] for ch, (a, p) in outlines().items()}
    OUT.write_text(json.dumps({"from": "Archivo, OFL 1.1, weight 800, width 84", "glyphs": G, "kern": kerning()}, separators=(",", ":"), ensure_ascii=False) + "\n")
    print(len(G), "glyphs,", sum(len(c) for a, cs in G.values() for c in cs), "points,", OUT.stat().st_size // 1024, "KB"); sys.exit(0)
