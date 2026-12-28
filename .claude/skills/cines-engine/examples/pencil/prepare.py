"""Make two plates for the reach and a clearly silent timing guide."""
from pathlib import Path
import sys
import wave
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"scripts"))
from storyboard_pen import Pen
from artist import lever, reach

folder = Path(sys.argv[1])
bg, fg = Pen(7), Pen(11)
lever(bg, down=False)
reach(fg)
bg.finish().save(folder/"switch.png")
hand = fg.finish().convert("RGBA")
hand.putalpha(fg.im.point(lambda v: 0 if v == 250 else 255))
hand.save(folder/"hand.png")
with wave.open(str(folder/"silent-guide.wav"), "wb") as guide:
    guide.setparams((2, 2, 48000, 0, "NONE", ""))
    guide.writeframes(bytes(12*48000*4))
