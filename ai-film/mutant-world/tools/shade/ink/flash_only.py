"""Post module for master v3: only the notan flash drawings of the ink pass.
The author chose the free version plus "the ink flash frames": the one- or two-frame
black/white/red hits at the impacts, not the longer inked runs (where Lucy reads as a
red splash). Each flash frame is drawn exactly as ink_frames draws it in its run."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ink_frames as I  # noqa: E402

FRAMES = {i for i in I.FRAMES if I.key_of(i) in I._BY[i]['flash']}


def apply(idx, rgb):
    return I.apply(idx, rgb) if idx in FRAMES else rgb
