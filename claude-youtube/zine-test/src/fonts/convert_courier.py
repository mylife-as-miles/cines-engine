#!/usr/bin/env python3
"""Convert the system's Courier 10 Pitch (Bitstream Type 1, xfonts-scalable) to an OpenType CFF font.

Chromium no longer renders Type 1 fonts, so the page loads this OTF with @font-face instead.
Needs fontTools (pip install fonttools). Usage:
    python3 src/fonts/convert_courier.py /usr/share/fonts/X11/Type1/c0419bt_.pfb src/fonts/Courier10Pitch.otf

Licence (from /usr/share/doc/xfonts-scalable/copyright): (c) Copyright 1989-1992, Bitstream Inc.,
Cambridge, MA. "You are hereby granted permission under all Bitstream propriety rights to use, copy,
modify, sublicense, sell, and redistribute the 4 Bitstream Charter (r) Type 1 outline fonts and the
4 Courier Type 1 outline fonts for any purpose and without restriction; provided, that this notice is
left intact on all copies of such fonts ..." The notice is copied into the font's name table.
"""
import sys
from fontTools.t1Lib import T1Font
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.fontBuilder import FontBuilder
from fontTools.agl import toUnicode

NOTICE = ("(c) Copyright 1989-1992, Bitstream Inc., Cambridge, MA. You are hereby granted permission under "
          "all Bitstream propriety rights to use, copy, modify, sublicense, sell, and redistribute the 4 "
          "Courier Type 1 outline fonts for any purpose and without restriction; provided, that this notice "
          "is left intact on all copies of such fonts. Converted to OpenType CFF with fontTools.")

src, dst = sys.argv[1], sys.argv[2]
t1 = T1Font(src)
t1.parse()
gs = t1.getGlyphSet()
order = [".notdef"] + sorted(n for n in gs.keys() if n != ".notdef")
charstrings, metrics, cmap = {}, {}, {}
for name in order:
    g = gs[name]
    rec = RecordingPen()
    g.draw(rec)  # running the charstring sets g.width
    pen = T2CharStringPen(g.width, gs)
    rec.replay(pen)
    charstrings[name] = pen.getCharString()
    metrics[name] = (g.width, 0)
    u = toUnicode(name)
    if len(u) == 1:
        cmap[ord(u)] = name

fb = FontBuilder(1000, isTTF=False)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupCFF("Courier10Pitch-Regular", {"FullName": "Courier 10 Pitch", "Notice": NOTICE}, charstrings, {})
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=800, descent=-200)
fb.setupNameTable({"familyName": "Courier 10 Pitch OTF", "styleName": "Regular", "copyright": NOTICE})
fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=860, usWinDescent=300)
fb.setupPost(isFixedPitch=1)
fb.save(dst)
print("wrote", dst, len(order), "glyphs")
