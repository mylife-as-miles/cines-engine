"""THE D-WORD intro, 30 s: the cel-passed picture (0-20 s), the author's title art (20-24 s), two credit cards
(24-30 s), with the author's own teaser theme song laid over.

The teaser song is a 12.25 s sung verse and a closing chord (about 3.5 s), then silence. To fill 30 s without
stretching or changing it, the verse plays twice: the first time its lines fall on the character cuts as planned
("Stan keeps chewing" on Stan's cut), the second time it runs over the floor and the title, and the closing chord lands on
the first credit and rings out under the second. The one join (end of the verse into its own start) is placed where
the rhythm lines up best, found by matching the beat pattern, with a short crossfade.

The picture's own office sound stays under the song, low; its first 2.6 s (Ron's cut) are muted because the model put a
stray voice there. Mixed to -16 LUFS integrated, true peak under -1 dBTP.

Usage: assemble_intro.py PICTURE.mp4 TEASER.mp4 TITLE.png|TITLE.mp4 OUT.mp4 [THEME.mp3 EDIT.json]
"""
import os
import subprocess
import sys
import tempfile

import cv2
import librosa
import numpy as np
import soundfile as sf

W, H, FPS = 1920, 1080, 24
PIC_END, TITLE_END, END = 20.0, 24.0, 30.0
CARDS = []  # set from the song: see main()
FONT_SMALL = "/usr/share/fonts/opentype/inter/Inter-SemiBoldItalic.otf"
FONT_BIG = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBoldItalic.otf"
SR = 48000
CHORD_END = 16.0


def card_background(seed=5):
    """A dark red card like the teaser's, with a soft paper texture and a vignette."""
    rng = np.random.default_rng(seed)
    base = np.zeros((H, W, 3), np.float32)
    base[:] = (24, 18, 92)  # BGR deep red
    n = cv2.resize(rng.standard_normal((H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    fine = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.0)
    base *= (1 + 0.10 * n + 0.04 * fine)[:, :, None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    base *= (1 - 0.45 * np.clip(r - 0.35, 0, 1))[:, :, None]
    return np.clip(base, 0, 255).astype(np.uint8)


def render_cards(tmp):
    bg = card_background()
    bgp = os.path.join(tmp, "card_bg.png")
    cv2.imwrite(bgp, bg)
    outs = []
    for i, (small, big, t0, t1) in enumerate(CARDS):
        d = t1 - t0
        out = os.path.join(tmp, f"card{i}.mp4")
        esc = lambda s: s.replace(":", r"\:").replace("'", r"\'")
        vf = (f"drawtext=fontfile={FONT_SMALL}:text='{esc(small)}':fontsize=64:fontcolor=0xF4E6CC:"
              f"x=(w-text_w)/2:y=h/2-120:shadowcolor=0x1a0607@0.8:shadowx=3:shadowy=4,"
              f"drawtext=fontfile={FONT_BIG}:text='{esc(big)}':fontsize=150:fontcolor=0xF4E6CC:"
              f"x=(w-text_w)/2:y=h/2-20:shadowcolor=0x1a0607@0.8:shadowx=5:shadowy=6,"
              f"fade=t=in:st=0:d=0.25,fade=t=out:st={d - 0.25}:d=0.25")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", bgp, "-t", str(d), "-r", str(FPS), "-vf", vf,
                        "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
        outs.append(out)
    return outs


def as_wav(path, tmp, name):
    out = os.path.join(tmp, name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), out], check=True)
    return out


def build_edited_song(song_path, edit_path, tmp):
    """A song cut to the intro by an edit list of [start, end] spans in the song, joined with short equal-power
    crossfades (used for the Lyria theme; see audio/theme/*_edit.json)."""
    import json
    edit = json.load(open(edit_path))
    y, _ = librosa.load(as_wav(song_path, tmp, "theme.wav"), sr=SR, mono=False)
    y = np.atleast_2d(y)
    xf = int(edit.get("crossfade_s", 0.025) * SR)
    out = np.zeros((y.shape[0], 0), np.float32)
    for a, b, *_ in edit["segments"]:
        seg = y[:, int(a * SR): int(b * SR)].astype(np.float32)
        if out.shape[1] == 0:
            out = seg
            continue
        ramp = np.linspace(0, np.pi / 2, xf)
        mixed = out[:, -xf:] * np.cos(ramp) + seg[:, :xf] * np.sin(ramp)
        out = np.concatenate([out[:, :-xf], mixed, seg[:, xf:]], axis=1)
    total = int(END * SR)
    out = out[:, :total]
    if out.shape[1] < total:
        out = np.concatenate([out, np.zeros((y.shape[0], total - out.shape[1]), np.float32)], axis=1)
    fo = int(0.3 * SR)
    out[:, -fo:] *= np.linspace(1, 0, fo)
    return out


def build_song(teaser):
    """The teaser song played through untouched (verse, then its closing chord on Piper's wink), then again from the
    top as the chord dies away; the second verse runs over the floor, the title and the credits, and its own closing
    chord is the ending, faded out at 30 s. No cut inside the music."""
    y, _ = librosa.load(teaser, sr=SR, mono=False, duration=CHORD_END + 0.5)
    y = np.atleast_2d(y)
    mono = y.mean(0)
    rms = librosa.feature.rms(y=mono, frame_length=2048, hop_length=480)[0]
    t = np.arange(len(rms)) * 480 / SR
    db = 20 * np.log10(rms + 1e-9)
    after = np.where((t > 11.5) & (t < 13.5))[0]
    chord = float(t[after[0] + np.argmax(np.diff(db[after[0]: after[-1] + 1]))])
    gone = np.where((t > chord + 2.0) & (db < -45))[0]  # the chord has died away
    end1 = float(t[gone[0]]) if len(gone) else CHORD_END
    first = y[:, : int(end1 * SR)]
    total = int(END * SR)
    second = y[:, : max(0, total - first.shape[1])]
    out = np.concatenate([first, second], axis=1)[:, :total]
    if out.shape[1] < total:
        out = np.concatenate([out, np.zeros((y.shape[0], total - out.shape[1]), np.float32)], axis=1)
    fo = int(1.5 * SR)
    out[:, -fo:] *= np.linspace(1, 0, fo)
    return out, end1, chord, end1 + chord


def main():
    pic, teaser, title, outp = sys.argv[1:5]
    tmp = tempfile.mkdtemp()
    if len(sys.argv) > 6:  # a new theme, cut to the intro by its edit list
        song = build_edited_song(sys.argv[5], sys.argv[6], tmp)
        verse2 = chord1 = chord2 = float("nan")
    else:
        song, verse2, chord1, chord2 = build_song(as_wav(teaser, tmp, "teaser.wav"))
    global CARDS
    CARDS = [("Created by", "Osita Miles", 24.0, 27.0), ("Written and Directed by", "Osita Miles", 27.0, END)]
    # picture 0-20, title 20-24, cards 24-30
    p0 = os.path.join(tmp, "pic.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-t", str(PIC_END), "-an", "-vf", f"fps={FPS},scale={W}:{H}",
                    "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", p0], check=True)
    t0 = os.path.join(tmp, "title.mp4")
    if title.lower().endswith((".mp4", ".mov")):  # an animated title card: its first seconds, on twos like the film
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", title, "-t", str(TITLE_END - PIC_END), "-an",
                        "-vf", f"scale={W}:{H}:flags=lanczos,fps=12,fps={FPS},format=yuv420p", "-c:v", "libx264",
                        "-crf", "14", t0], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", title, "-t", str(TITLE_END - PIC_END), "-r",
                        str(FPS), "-vf", f"scale={W}:{H}:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "14",
                        t0], check=True)
    cards = render_cards(tmp)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for p in [p0, t0] + cards:
            f.write(f"file '{p}'\n")
    vid = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)

    print("chord 1 at %.2f s, song again from %.2f s, its chord at %.2f s" % (chord1, verse2, chord2))
    # the picture's office sound, low, muted under Ron's cut (stray voice), faded out at the title
    room, _ = librosa.load(as_wav(pic, tmp, "room.wav"), sr=SR, mono=False, duration=PIC_END)
    room = np.atleast_2d(room)
    if room.shape[0] == 1:
        room = np.vstack([room, room])
    env = np.ones(room.shape[1], np.float32)
    env[: int(2.64 * SR)] = 0
    ramp = int(0.3 * SR)
    env[int(2.64 * SR): int(2.64 * SR) + ramp] = np.linspace(0, 1, ramp)
    env[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    room = room * env * (10 ** (-16 / 20))
    mix = song.copy()
    if mix.shape[0] == 1:
        mix = np.vstack([mix, mix])
    mix[:, : room.shape[1]] += room[:, : mix.shape[1]]
    wav = os.path.join(tmp, "mix.wav")
    sf.write(wav, mix.T, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-t", str(END), outp], check=True)
    print("wrote", outp)


if __name__ == "__main__":
    main()
