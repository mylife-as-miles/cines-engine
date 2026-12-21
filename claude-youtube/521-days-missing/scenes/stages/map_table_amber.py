"""The map table's amber after the grade (see map_table.py).

shoot.py's grade desaturates everything (hue=s=0.55) and AgX pulls a bright amber toward a pale beige, so the signal
colour cannot survive the grade on its own. The amber variant therefore renders a matte (the amber light alone on
black) and this module:

  recolour_matte(path)          turns that raw AgX matte into the film's amber in display space: each pixel is the
                                matte's intensity (normalised so the thread's core is 1.0) times AMBER_DISPLAY;
  composite(graded, matte)      lays the matte over the graded frame as the edit would after the grade: where the
                                matte has intensity a, the graded pixel moves by a toward AMBER_DISPLAY scaled to the
                                graded pixel's own luminance, so grain, shading and defocus stay the frame's own.

Plain numpy and ffmpeg: no Blender needed, so the edit can run it on any later grade of the raw frame too:
    python3 map_table_amber.py <graded.png> <matte.png> [<out.png>]
"""
import subprocess
import sys

import numpy as np

AMBER_DISPLAY = np.array([255.0, 160.0, 40.0])      # the film's AMBER (1.0, 0.5, 0.14) as the graphics show it
LUMA = np.array([0.2126, 0.7152, 0.0722])


def _size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], check=True, capture_output=True, text=True).stdout.strip()
    w, h = (int(v) for v in out.split(",")[:2])
    return w, h


def read(path):
    w, h = _size(path)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float64)


def write(path, img):
    h, w, _ = img.shape
    data = np.clip(np.round(img), 0, 255).astype(np.uint8).tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                    "-i", "-", path], input=data, check=True)


def recolour_matte(path):
    """Raw AgX matte -> intensity x AMBER_DISPLAY, in place. Returns (peak rgb, the normalising level)."""
    m = read(path)
    inten = m.max(axis=2) / 255.0
    lit = inten[inten > 0.02]
    ref = float(np.percentile(lit, 99.7)) if lit.size > 50 else 1.0
    ref = max(ref, 0.05)
    a = np.clip(inten / ref, 0.0, 1.0) ** 0.85
    out = a[..., None] * AMBER_DISPLAY
    write(path, out)
    return out.reshape(-1, 3)[np.argmax(a)].round().tolist(), round(ref, 4)


def composite(graded_path, matte_path, out_path=None, strength=1.0):
    """Lay the recoloured matte over the graded frame (in place unless out_path)."""
    g = read(graded_path)
    m = read(matte_path)
    # the matte is display-referred (AgX): raise it toward linear so a broad dim glow stays faint and the cores win
    a = np.clip((m.max(axis=2) / 255.0) ** 1.6 * strength, 0.0, 1.0)[..., None]
    lum = (g * LUMA).sum(axis=2, keepdims=True)
    amber_lum = float((AMBER_DISPLAY * LUMA).sum())
    target = AMBER_DISPLAY * np.clip(lum / amber_lum * 1.12, 0.0, 1.5)
    out = g * (1.0 - a) + target * a
    write(out_path or graded_path, out)
    core = a[..., 0] > 0.9
    return out[core].mean(axis=0).round().tolist() if core.any() else None


if __name__ == "__main__":
    graded, matte = sys.argv[1], sys.argv[2]
    print(composite(graded, matte, sys.argv[3] if len(sys.argv) > 3 else None))
