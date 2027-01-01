"""Cuts lock_empty.png and lock_card.png to 1170 x 2593 with round, transparent corners (radius 138): python gfx/chat/lock_round.py FOLDER"""
import sys
from PIL import Image, ImageDraw
for n in ("lock_empty", "lock_card"):
    f = f"{sys.argv[1]}/{n}.png"; a = Image.open(f).convert("RGB"); a = a.crop((0, 0, 1170, 2593)); m = Image.new("L", (4680, 10372), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 4679, 10371), 552, fill=255); a.putalpha(m.resize(a.size, Image.LANCZOS)); a.save(f)
