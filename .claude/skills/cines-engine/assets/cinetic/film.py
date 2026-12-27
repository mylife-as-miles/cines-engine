"""The film, on Cinetic Studio. Every word, time, colour and file lives in design/plan.json; this file only draws.

    C=.claude/skills/cines-engine/scripts/cinetic/cinetic            # from the repo root; `$C setup` once per container
    $C run <folder>/film/film.py sheet                               # 16 even moments on one picture (or: sheet 30 34 38 ...)
    $C run <folder>/film/film.py proof 90 210                        # these frames as a movie, no sound
    $C run <folder>/film/film.py movie                               # everything, mixed to -14 LUFS, in out/

plan.json (paths are relative to the film's folder)
  frame    [1920, 1080], or [1080, 1920] for a Short: words then keep clear of the platform's buttons and captions
  voice    {"file": "audio/vo/voice.wav", "words": "audio/vo/words.json", "at": 0.4, "stop": 5.3}
           words from `$C words voice.wav words.json --script script.txt`; at: film second where it starts; stop: where to leave the take
  music    {"file": "audio/score/score.mp3", "start": 0, "db": -6, "fade": 1.2}      db: against the voice where nobody speaks
  footage  {"kitchen": {"file": "footage/shot.mp4", "frames": [0, 120]}}             source frames; draw it from TAKES["kitchen"]
  cues     [{"file": "audio/sfx/tap.wav", "on": "lands", "db": -22, "why": "..."}]   on: the attack falls on this spoken word
           or "at": 1.52 for a film second; "plus": 0.1 to shift either
  lines    "rows" of what the screen shows, each row in the pieces that arrive together. With a voice the times come from the spoken
           words (add "say", one entry per piece, when the voice uses other words, and "after" in seconds when a phrase is said twice).
           Without one, give "at", one second per piece.

This is plumbing, not a look: replace shot_first and shot_end. The handbook page is references/cinetic.md.
"""
import contextlib, json, sys
from pathlib import Path

import cines
from cines import ft, fx, g, kt, lt, motion, np, sk, st

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "out"
PLAN = json.loads((HERE / "design/plan.json").read_text("utf8"))
W, H = FRAME = tuple(PLAN["frame"])
FPS, SECONDS, LOOK = PLAN["fps"], PLAN["seconds"], PLAN["look"]
FACE = str(HERE / LOOK["face"])  # an absolute path stays as it is
GROUND, INK, ACCENT = (0xFF000000 | int(LOOK[k].lstrip("#"), 16) for k in ("ground", "ink", "accent"))
TAKES = {}
VOICE = None
if PLAN["voice"]:
    VOICE = cines.Voice(HERE / PLAN["voice"]["words"], fps=FPS, at=PLAN["voice"].get("at", 0), audio=HERE / PLAN["voice"]["file"])


def line(name, size=LOOK["size"], **how):
    """A line of the plan: one (phrase, onset frames) per row. `how` goes to cines.stack (center, left, leading, box)."""
    x = PLAN["lines"][name]
    pieces = [piece for row in x["rows"] for piece in row]
    on = VOICE.on(pieces, say=x.get("say"), after=x.get("after", 0) * FPS) if VOICE else [round(t * FPS) for t in x["at"]]
    runs, rows = cines.stack(FACE, [" ".join(row) for row in x["rows"]], size=size, frame=FRAME, **how), []
    for run, row in zip(runs, x["rows"]):
        rows.append((kt.Phrase(run, row), on[:len(row)]))
        on = on[len(row):]
    return rows


def say(c, rows, f, color):
    for phrase, on in rows:
        for word in phrase.read(f, on, half=2, offset=(0, 14), balance=True, lead=3, move=15):
            word.draw(c, color, blur=3)


# ---- shape type once, up here; a frame only moves it ---------------------------------------------------------------------------

FIRST, END = line("first"), line("end")
CUTS = [END[0][1][0] - 6]


def shot_first(c, f, t):
    c.clear(GROUND)
    # footage: ft.fill(c, TAKES["kitchen"].at(t), any_path, box=(0, 0, W, H), focus=(.5, .4)), where t is seconds into the source
    say(c, FIRST, f, INK)


def shot_end(c, f, t):
    c.clear(ACCENT)
    say(c, END, f, GROUND)


def scene(t, frame):
    """One picture. t is the moment inside the shutter, frame the integer frame: choose the shot by frame, move by t."""
    surface = sk.Surface(W, H)
    (shot_first if frame < CUTS[0] else shot_end)(surface.getCanvas(), t * FPS, t)
    return g.rgb(surface.makeImageSnapshot())


def samples(t):
    """Exposures per frame. Four is enough until large type moves fast; give those seconds 12 to 20."""
    return 4


# ---- commands ------------------------------------------------------------------------------------------------------------------

def fresh(name):
    OUT.mkdir(exist_ok=True)
    (OUT / name).unlink(missing_ok=True)
    return OUT / name


def cue(x):
    """A sound whose loudest moment falls on a spoken word or on a film second."""
    at = VOICE.on([x["on"]], after=x.get("after", 0) * FPS)[0] / FPS + VOICE.lead if "on" in x else x["at"]
    y = st._decode(str(HERE / x["file"]), 0, 20)
    start, length = x.get("start", 0), x.get("length", len(y) / st.RATE - x.get("start", 0))
    part = np.abs(y[round(start * st.RATE):round((start + length) * st.RATE)]).max(1)
    return st.Cue(str(HERE / x["file"]), round((at + x.get("plus", 0)) * FPS), 1000 * (start + int(part.argmax()) / st.RATE), start, length,
                  x["db"], x["why"])


def sound(picture):
    v, m = PLAN["voice"], PLAN["music"] or {}
    music, fade = HERE / m["file"] if m else None, m.get("fade", 1.2)
    if v:
        bed = cines.under_voice(HERE / v["file"], music, SECONDS, at=v.get("at", 0), voice_stop=v.get("stop"),
                                music_start=m.get("start", 0), music_db=m.get("db", -6), fade=fade)
    elif m:
        bed = (str(music), m.get("start", 0))
    else:
        return print("The plan has no voice and no music yet: out/picture.mp4 is silent.")
    print(st.finish(str(picture), str(fresh("film.mp4")), SECONDS, FPS, bed, [cue(x) for x in PLAN["cues"]], fade=.05 if v else fade,
                    lufs=-14, max_peak=-1.5, log=str(fresh("cues.json"))))


if __name__ == "__main__":
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else "sheet"), [int(x) for x in sys.argv[2:]]
    with contextlib.ExitStack() as opened:
        for name, x in PLAN["footage"].items():
            TAKES[name] = opened.enter_context(cines.clip(HERE / x["file"], *x["frames"], max_mib=3000))
        if what == "sheet":
            cines.sheet(scene, rest or np.linspace(0, SECONDS * FPS - 1, 16).round().astype(int).tolist(), fresh("sheet.jpg"), fps=FPS)
        elif what == "proof":
            cines.render(scene, fresh("proof.mp4"), SECONDS, fps=FPS, start=rest[0], stop=rest[1], samples=samples, cuts=CUTS)
        elif what == "movie":
            picture = fresh("picture.mp4")
            cines.render(scene, picture, SECONDS, fps=FPS, samples=samples, cuts=CUTS)
            sound(picture)
        else:
            sys.exit(__doc__)
