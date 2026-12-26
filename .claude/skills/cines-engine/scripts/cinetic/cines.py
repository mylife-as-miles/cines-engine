"""cines-engine on Cinetic Studio: one import for a film script, run with `scripts/cinetic/cinetic run film.py`.

    import cines
    from cines import ft, fx, g, kt, lt, motion, np, sk, st     # Cinetic's modules under the names its guides use

Cinetic draws, times and checks. This file adds what the studio already knows how to do: put type on the voice (Voice), hold the
music under it (under_voice), deliver a graphics layer with alpha for client footage (layer), look before rendering (sheet) and
render on every core (render, clip).
"""
import contextlib, json, multiprocessing, re, subprocess as sp, tempfile
from pathlib import Path

import cv2 as cv
import numpy as np
import skia as sk

import footage as ft
import fx
import graphic as g
import kinetic as kt
import lettering as lt
import motion
import stage as st

cv.setNumThreads(1)  # OpenCV's pool does not survive the fork in render()


# ---------------------------------------------------------------- type on the voice

def _norm(w):
    return re.sub(r"[^\w]", "", w.casefold())


class Voice:
    """The spoken words of a take, as frames of the film.

    words: a words.json of ours ({"words": [{"w", "t0", "t1"}]} or the bare list; `cinetic words` writes one), or the JSON that
    ElevenLabs' /with-timestamps endpoint returns. at: the film second where the take starts. lead: how long before the sound the
    type arrives; 0.05 to 0.15 s reads as together, later reads as late.
    """

    def __init__(self, words, *, fps=60, at=0., lead=.06):
        data = json.loads(Path(words).read_text("utf8")) if isinstance(words, (str, Path)) else words
        if isinstance(data, dict) and "alignment" in data:
            a, row = data["alignment"], []
            for ch, t0, t1 in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
                if ch.isspace():
                    row.append(None)
                elif row and row[-1]:
                    row[-1]["w"] += ch; row[-1]["t1"] = t1
                else:
                    row.append({"w": ch, "t0": t0, "t1": t1})
            data = [w for w in row if w]
        self.words = data["words"] if isinstance(data, dict) else data
        self.fps, self.at, self.lead = fps, at, lead

    def _find(self, spoken, after):
        want = [_norm(w) for w in spoken.split() if _norm(w)]
        have = [_norm(w["w"]) for w in self.words]
        for i in range(len(have) - len(want) + 1):
            if have[i:i + len(want)] == want and (self.words[i]["t0"] + self.at) * self.fps >= after - 1e-6:
                return i
        raise ValueError(f"The voice never says {spoken!r} after frame {after}. Check words.json, or pass say=[...] when the screen "
                         "and the voice use different words.")

    def on(self, groups, *, say=None, after=0):
        """One onset frame per group of a line, ready for kinetic.Phrase.read(frame, onsets, ...)."""
        spoken = list(groups if say is None else say)
        if len(spoken) != len(groups):
            raise ValueError("Give say one entry per group on screen.")
        i, frames = self._find(" ".join(spoken), after), []
        for part in spoken:
            frames.append(round((self.words[i]["t0"] + self.at - self.lead) * self.fps))
            i += sum(bool(_norm(w)) for w in part.split())
        return frames

    def end(self, spoken, *, after=0):
        """The frame where the last word of a phrase stops sounding."""
        i = self._find(spoken, after) + sum(bool(_norm(w)) for w in spoken.split()) - 1
        return round((self.words[i]["t1"] + self.at) * self.fps)


# ---------------------------------------------------------------- look, render, layer

_takes = []


@contextlib.contextmanager
def clip(path, first, stop, **options):
    """footage.clip that render() can share between its workers. Source frames, stop exclusive."""
    with ft.clip(path, first, stop, **options) as take:
        _takes.append(take)
        try:
            yield take
        finally:
            _takes.remove(take)


def sheet(scene, frames, out, *, fps=60, width=640, cols=4, samples=1):
    """Chosen frames of a scene on one labelled picture, with nothing encoded. Look here first."""
    cells = []
    for f in frames:
        im = st.expose(scene, f, fps, samples)
        im = cv.resize(im, (width, round(im.shape[0] * width / im.shape[1])), interpolation=cv.INTER_AREA)
        for color, weight in ((0, 4), (255, 1)):
            cv.putText(im, f"{f}  {f / fps:.2f}s", (10, 24), cv.FONT_HERSHEY_SIMPLEX, .6, (color,) * 3, weight, cv.LINE_AA)
        cells.append(im)
    cells += [np.zeros_like(cells[0])] * (-len(cells) % cols)
    rows = [np.hstack(cells[i:i + cols]) for i in range(0, len(cells), cols)]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    cv.imwrite(str(out), cv.cvtColor(np.vstack(rows), cv.COLOR_RGB2BGR))


def _part(scene, out, seconds, options):
    for take in _takes:  # a fork shares one file position; give this worker its own
        take._file, take._last = open(f"/proc/self/fd/{take._file.fileno()}", "rb"), None
    st.render(scene, out, seconds, threads=1, **options)


def render(scene, out, seconds, *, fps=60, start=0, stop=None, workers=4, **options):
    """stage.render on several cores: consecutive parts, joined without encoding again. Same options (samples, cuts, crf, ...)."""
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    stop = round(seconds * fps) if stop is None else stop
    edges = np.unique(np.linspace(start, stop, workers + 1).round().astype(int)).tolist()
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        jobs, fork = [], multiprocessing.get_context("fork")
        for a, b in zip(edges, edges[1:]):
            part = f"{tmp}/{a}.mp4"
            p = fork.Process(target=_part, args=(scene, part, seconds, {**options, "fps": fps, "start": a, "stop": b}))
            p.start()
            jobs.append((p, (a - start, b - start, part)))
        for p, _ in jobs:
            p.join()
        if any(p.exitcode for p, _ in jobs):
            raise RuntimeError("A render worker failed; its traceback is above.")
        st.stitch([job for _, job in jobs], str(out), fps=fps)


def layer(draw, out, seconds, *, size=(1920, 1080), fps=24, start=0, stop=None, samples=1, shutter=.42):
    """Render draw(canvas, t, frame) on nothing, as a .mov with alpha (QuickTime RLE) to overlay on footage with ffmpeg.

    Use the footage's own frame rate. The same draw function can be called inside a full scene.
    """
    if Path(out).exists():
        raise FileExistsError(out)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    w, h = size
    stop = round(seconds * fps) if stop is None else stop
    ff = sp.Popen(["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgba", "-video_size", f"{w}x{h}", "-framerate", str(fps),
                   "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(out)], stdin=sp.PIPE)
    surface = sk.Surface(w, h)
    info = sk.ImageInfo.Make(w, h, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType)
    pixels = np.empty((h, w, 4), np.uint8)
    try:
        for i in range(start, stop):
            total = np.zeros((h, w, 4), np.float32)
            for t in st.shutter_times(i, fps, samples, shutter):
                canvas = surface.getCanvas()
                canvas.clear(0)
                draw(canvas, t, i)
                surface.readPixels(info, pixels, w * 4, 0, 0)
                total += pixels
            total /= samples
            alpha = total[..., 3:]
            total[..., :3] = np.divide(total[..., :3] * 255, alpha, out=np.zeros_like(total[..., :3]), where=alpha > 0)
            ff.stdin.write(np.rint(total).clip(0, 255).astype(np.uint8).tobytes())
    finally:
        ff.stdin.close()
        code = ff.wait()
    if code:
        raise RuntimeError("The alpha encoder failed.")


# ---------------------------------------------------------------- sound

def _read(path, seconds, start=0.):
    raw = sp.check_output(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(seconds), "-i", str(path), "-ac", "2", "-ar", str(st.RATE),
                           "-f", "f32le", "-"])
    x = np.frombuffer(raw, "<f4").reshape(-1, 2)
    out = np.zeros((round(seconds * st.RATE), 2), np.float32)
    out[:len(x)] = x[:len(out)]
    return out


def under_voice(voice, music, seconds, *, at=0., voice_start=0., voice_stop=None, music_start=0., music_db=-6., below=12., most=10.,
                attack=.06, release=.45, fade=1.2):
    """Voice and music as one stereo bed for stage.finish, ducked the studio's way (references/sound.md, section 8).

    The music plays music_db against the voice where nobody speaks. Under speech it goes down until it sits `below` dB under the
    voice's one-second level, by `most` dB at most. at: film second where the voice starts. voice_start and voice_stop trim the take.
    music=None gives the voice alone.
    """
    n, ms = round(seconds * st.RATE), st.RATE // 1000
    span = seconds - at if voice_stop is None else min(seconds - at, voice_stop - voice_start)
    v = np.zeros((n, 2), np.float32)
    take = _read(voice, span, voice_start)
    edge = min(len(take), round(.03 * st.RATE))
    take[-edge:] *= np.linspace(1, 0, edge)[:, None]
    a = round(at * st.RATE)
    v[a:a + len(take)] = take[:n - a]
    if music is None:
        return v
    m = _read(music, seconds, music_start)

    def level(x):  # one-second RMS in dB, once a millisecond
        power = np.concatenate([[0.], np.cumsum((x[:len(x) // ms * ms] ** 2).mean(1).reshape(-1, ms).mean(1))])
        i = np.arange(len(power) - 1)
        lo, hi = np.maximum(i - 500, 0), np.minimum(i + 500, len(power) - 1)
        return 10 * np.log10((power[hi] - power[lo]) / (hi - lo) + 1e-9)

    lv = level(v)
    talk = lv > lv.max() - 30
    speech = float(np.mean(lv[talk]))
    lm = level(m)
    gain = speech + music_db - float(np.mean(lm[lm > lm.max() - 30]))
    want = np.where(talk, -np.clip(lm + gain - (lv - below), 0, most), 0.)
    up, down = np.exp(-1 / (attack * 1000)), np.exp(-1 / (release * 1000))
    env, now = np.empty_like(want), 0.
    for i, w in enumerate(want):
        now = w + (now - w) * (up if w < now else down)
        env[i] = now
    db = np.interp(np.arange(n) / ms, np.arange(len(env)), env + gain)
    m *= (10 ** (db / 20))[:, None].astype(np.float32)
    tail = round(fade * st.RATE)
    m[-tail:] *= (np.cos(np.linspace(0, np.pi / 2, tail)) ** 2)[:, None].astype(np.float32)
    return v + m
