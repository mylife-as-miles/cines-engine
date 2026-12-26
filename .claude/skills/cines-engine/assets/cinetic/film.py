"""The film, on Cinetic Studio. Every word, time, colour and sound file lives in design/plan.json; this file only draws.

    C=.claude/skills/cines-engine/scripts/cinetic/cinetic            # from the repo root; `$C setup` once per container
    $C run <studio>/<slug>/film/film.py sheet                        # 16 even moments on one picture (or: sheet 30 34 38 ...)
    $C run <studio>/<slug>/film/film.py proof 90 210                 # these frames as a movie, no sound
    $C run <studio>/<slug>/film/film.py movie                        # everything, mixed to -14 LUFS, in out/

plan.json
  voice  {"file": "audio/vo/voice.wav", "words": "audio/vo/words.json", "at": 0.4}   `$C words voice.wav words.json --script script.txt`
  music  {"file": "audio/score/score.mp3", "start": 0, "db": -6}                     db: against the voice where nobody speaks
  cues   [{"file": "audio/sfx/tap.wav", "at": 1.52, "db": -20, "why": "the row lands"}]   at: the second its attack is heard
  lines  "groups" is what the screen shows, in the pieces that arrive together. With a voice the times come from the spoken words
         (add "say" when the voice uses other words, "after" in seconds when a phrase is said twice). Without one, give "at".

This is plumbing, not a look: replace shot_first and shot_end. The handbook page is references/cinetic.md.
"""
import json, sys
from pathlib import Path

import cines
from cines import ft, fx, g, kt, lt, motion, np, sk, st

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "out"
PLAN = json.loads((HERE / "design/plan.json").read_text("utf8"))
FPS, SECONDS, LOOK = PLAN["fps"], PLAN["seconds"], PLAN["look"]
FACE = LOOK["face"]
GROUND, INK, ACCENT = (0xFF000000 | int(LOOK[k].lstrip("#"), 16) for k in ("ground", "ink", "accent"))
VOICE = PLAN["voice"] and cines.Voice(HERE / PLAN["voice"]["words"], fps=FPS, at=PLAN["voice"].get("at", 0))


def line(name, **how):
    """A line of the plan as (phrase, onset frames)."""
    x = PLAN["lines"][name]
    phrase = kt.Phrase(kt.title(FACE, " ".join(x["groups"]), **how), x["groups"])
    if VOICE:
        return phrase, VOICE.on(x["groups"], say=x.get("say"), after=x.get("after", 0) * FPS)
    return phrase, [round(t * FPS) for t in x["at"]]


# ---- shape type once, up here; a frame only moves it ---------------------------------------------------------------------------

FIRST, FIRST_ON = line("first", size=104)
END, END_ON = line("end", size=104)
CUTS = [END_ON[0] - 6]


def shot_first(c, f, t):
    c.clear(GROUND)
    for word in FIRST.read(f, FIRST_ON, half=2, offset=(0, 14), balance=True, lead=3, move=15):
        word.draw(c, INK, blur=3)


def shot_end(c, f, t):
    c.clear(ACCENT)
    for word in END.read(f, END_ON, half=2, offset=(0, 14)):
        word.draw(c, GROUND, blur=3)


def scene(t, frame):
    """One picture. t is the moment inside the shutter, frame the integer frame: choose the shot by frame, move by t."""
    surface = sk.Surface(1920, 1080)
    (shot_first if frame < CUTS[0] else shot_end)(surface.getCanvas(), t * FPS, t)
    return g.rgb(surface.makeImageSnapshot())


# ---- commands ------------------------------------------------------------------------------------------------------------------

def fresh(name):
    OUT.mkdir(exist_ok=True)
    (OUT / name).unlink(missing_ok=True)
    return OUT / name


def cue(x):
    """A sound whose loudest moment falls on the film second x["at"]."""
    y = st._decode(str(HERE / x["file"]), 0, 20)
    start, length = x.get("start", 0), x.get("length", len(y) / st.RATE - x.get("start", 0))
    part = np.abs(y[round(start * st.RATE):round((start + length) * st.RATE)]).max(1)
    return st.Cue(str(HERE / x["file"]), round(x["at"] * FPS), 1000 * (start + int(part.argmax()) / st.RATE), start, length, x["db"], x["why"])


def bed():
    v, m = PLAN["voice"], PLAN["music"] or {}
    music = HERE / m["file"] if m else None
    if v:
        return cines.under_voice(HERE / v["file"], music, SECONDS, at=v.get("at", 0), voice_stop=v.get("stop"),
                                 music_start=m.get("start", 0), music_db=m.get("db", -6))
    return (str(music), m.get("start", 0)) if m else None


if __name__ == "__main__":
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else "sheet"), [int(x) for x in sys.argv[2:]]
    if what == "sheet":
        cines.sheet(scene, rest or np.linspace(0, SECONDS * FPS - 1, 16).round().astype(int).tolist(), fresh("sheet.jpg"), fps=FPS)
    elif what == "proof":
        cines.render(scene, fresh("proof.mp4"), SECONDS, fps=FPS, start=rest[0], stop=rest[1], cuts=CUTS)
    elif what == "movie":
        picture = fresh("picture.mp4")
        cines.render(scene, picture, SECONDS, fps=FPS, samples=4, cuts=CUTS)
        if bed() is None:
            print("The plan has no voice and no music yet: out/picture.mp4 is silent.")
        else:
            print(st.finish(str(picture), str(fresh("film.mp4")), SECONDS, FPS, bed(), [cue(x) for x in PLAN["cues"]], lufs=-14,
                            max_peak=-1.5, log=str(fresh("cues.json"))))
    else:
        sys.exit(__doc__)
