"""The fine detail of every place, added after the place is built and before its picture is taken.

    import detail; detail.dress("her_kitchen", "phone_night")      # shoot.py does this by itself; a filming script of its own needs this one line after build()

Four parts, always in this order, each a file of its own with PLACES = {"<place>": function(cam)}:
    shape    edges, chips, bends, loose threads, gaps: what the outline shows
    clutter  small things lying where people leave them, each resting on something
    surface  wear on edges, dust in corners, age by material, stains and scratches laid on top
    through  light inside things and through them, and what shiny things have to mirror
READY.json says which parts a place uses: {"her_kitchen": ["clutter", "surface"]}. Only the lead adds to it, after seeing before and after.
To try a part that is not in there yet: DETAIL=clutter,surface (or DETAIL=none for the bare place).
"""
import importlib
import json
import os
import time

ORDER = ("shape", "clutter", "surface", "through")
HERE = os.path.dirname(os.path.abspath(__file__))


def parts(stage):
    want = os.environ.get("DETAIL")
    if want is not None:
        want = [p for p in want.replace(" ", "").split(",") if p and p != "none"]
        wrong = set(want) - set(ORDER)
        if wrong:
            raise ValueError(f"DETAIL: no such part {sorted(wrong)}; there are {ORDER}")
    else:
        with open(os.path.join(HERE, "READY.json")) as f:
            want = json.load(f).get(stage, [])
    return [p for p in ORDER if p in want]


def dress(stage, cam=None):
    done = []
    for p in parts(stage):
        t = time.time()
        fn = importlib.import_module(f"detail.{p}").PLACES.get(stage)
        if fn is None:
            raise KeyError(f"detail.{p} has nothing for {stage}")
        fn(cam)
        done.append(p)
        print(f"DETAIL {stage} {cam}: {p} {time.time() - t:.1f} s", flush=True)
    return done
