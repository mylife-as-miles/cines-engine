# What a viewer sees happen in the page and night shots, taken from the shots' own code (no rendering):
#   events.py OUTDIR SHOT ...  ->  OUTDIR/<shot>.json: [[seconds from the shot's first frame, "what happens", x on screen 0..1, strength 0..1], ...]
# The code is the workspace copy (night_ws/gfx3: shots_page with the eased 06-06 push, shots_night as it stands).
import json, math, sys, types
from pathlib import Path
WS = Path("$WORK/night_ws"); sys.path.insert(0, str(WS / "gfx3"))
try: open("/proc/self/autogroup", "w").write("10")
except OSError: pass
import numpy as np
from gl import FPS
import shots_page as sp

L = sp.layout(); EDL = {s["id"]: s for s in json.loads((WS / "design/edit/EDL_v2.json").read_text())["shots"]}


def card(cid):                                                     # the card's geometry as Page.card gives it, without its textures
    c = L["cards"][cid]; it = c["items"]
    head = [sp.mask_rect(i, L) for i in it if i.get("mask") == "N" and i["st"] == "head"]; name = [sp.mask_rect(i, L) for i in it if i.get("mask") == "N"]
    return dict(size=(L["CW"], c["h"]), bars=[sp.mask_rect(i, L) for i in it if "mask" in i], hero=head[0] if head else None, name=name[0],
                photo=c["photo"] or (0, 0, 0, 0), items=it, date=c["date"], dateAt=c["dateAt"])


class G:
    w, h = 960, 540
    def target(s, *a, **k): return types.SimpleNamespace(color_attachments=[None])


P = types.SimpleNamespace(card=card, L=L, g=G(), closeup=lambda *a, **k: None, _n=4, _sh=.5)
sp.land_of = lambda g: None


def find(fn, name, seen=None):
    """A variable the shot's frame function closes over, looked for through the nested closures."""
    seen = seen or set()
    if id(fn) in seen or not getattr(fn, "__closure__", None): return None
    seen.add(id(fn))
    for nm, c in zip(fn.__code__.co_freevars, fn.__closure__):
        try: v = c.cell_contents
        except ValueError: continue
        if nm == name: return v
    for c in fn.__closure__:
        try: v = c.cell_contents
        except ValueError: continue
        if callable(v) and hasattr(v, "__closure__"):
            r = find(v, name, seen)
            if r is not None: return r
    return None


def X(cam, p):
    (nx, ny), w = cam.ndc(np.asarray(p, float), 16 / 9); return None if w <= 0 else round(float(np.clip((nx + 1) / 2, 0, 1)), 3)


def ev(t, what, x, k): return [round(float(t), 3), what, x, round(float(k), 2)]


def make(shot):
    dur = EDL[shot]["frames"] / FPS
    if shot in ("v2-09-02", "v2-09-03", "v2-09-04", "v2-09-05"):
        import shots_night as sn; sn.MEASURE = True; return sn.SHOTS[shot](P, shot, dur), dur, sn
    return sp.SHOTS[shot](P, shot, dur), dur, sp


def events(shot):
    f, dur, mod = make(shot); scene = find(f, "scene"); cam = lambda t: scene(t)["cam"]; E = []
    if shot == "v2-04-08":                                         # the storm: sheets fly past, card A swings in to the front
        read, stranger = find(f, "read"), find(f, "stranger"); eye, fly, slots, scr, F, Gs = (find(f, k) for k in ("eye", "fly", "slots", "scr", "F", "G"))
        ts = np.arange(0, dur, 1 / FPS); passes = []
        for sl, fl in [*zip(slots, F), *zip(scr, Gs)]:
            d = [np.linalg.norm(fly(fl, sl["c"], np.eye(3), t)[0] - eye(t)) for t in ts]; i = int(np.argmin(d)); t = ts[i]
            x = X(cam(t), fly(fl, sl["c"], np.eye(3), t)[0])
            if x is not None and 0.02 < x < 0.98: passes.append((d[i], t, x))
        for d, t, x in sorted(passes)[:3]:                         # strength from how much of the view the sheet fills as it passes
            print(f"   sheet pass at {t:.3f}s, {d:.0f} from the lens", flush=True); E.append(ev(t, "a sheet sweeps past close to the lens", x, min(1, max(.3, 2 * math.atan(450 / d) / math.radians(90)))))
        on0 = min(g["on"] for g in Gs); sc0 = scr[int(np.argmin([g["on"] for g in Gs]))]
        E.append(ev(on0, "the first screens light up among the sheets, one after another", X(cam(on0), fly(Gs[int(np.argmin([g['on'] for g in Gs]))], sc0["c"], np.eye(3), on0)[0]), .25))
        S = scene(read); MA = S["sheets"][-1]["M"]; E.append(ev(read, "card A swings in and lands in front, headline framed", X(S["cam"], sp.card_pt(MA, find(f, "hl"))), 1.0))
    elif shot == "v2-04-09":                                       # the minute: the dive lands on 9:44, focus slides to p.m.
        texted, good, rack, nine, pm = (find(f, k) for k in ("texted", "good", "rack", "nine", "pm"))
        E.append(ev(texted - .15, "light wakes in the line under the time", X(cam(texted - .15), (nine + pm) / 2), .45))
        E.append(ev(good, "the dive lands on the 9 of 9:44 p.m.", X(cam(good), nine), .8))
        E.append(ev(rack, "focus slides along the line from the 9 to p.m.", X(cam(rack), pm), .3))
    elif shot == "v2-06-05":                                       # the words lift off the paper; Utah opens onto the land
        on, R, open_t = find(f, "on"), find(f, "R"), find(f, "open_t"); its = find(f, "its")
        for k in ("15-year-old", "missing", "Utah"):
            r = R[k]; p = ((r[0] + r[2]) / 2, -(r[1] + r[3]) / 2, 6.0); E.append(ev(on[k], f'"{k}" lifts off the paper', X(cam(on[k]), p), .7))
        r = R["Utah"]; E.append(ev(open_t, '"Utah" opens and the land shows through its letters', X(cam(open_t), ((r[0] + r[2]) / 2, -(r[1] + r[3]) / 2, 8.0)), .6))
    elif shot == "v2-06-06":                                       # her bar heats, her line runs out of frame, the bars behind light
        girl, stories, tC, tD, MC, MD = (find(f, k) for k in ("girl", "stories", "tC", "tD", "MC", "MD")); tl = tC - .5
        hero = card("B")["hero"]; hx, hy = (hero[0] + hero[2]) / 2, (hero[1] + hero[3]) / 2
        E.append(ev(0.0, "the page slides by under the lens as the view swings in; it settles by 2.3 s", X(cam(0.0), (hx, -hy, 0)), .5))
        E.append(ev(girl - .04, "her bar heats from black to signal orange", X(cam(girl - .04), (hx, -hy, 0)), .8))
        E.append(ev(stories - .02, "her line leaves the bar", X(cam(stories - .02), (hero[2], -hy, 0)), .6))
        E.append(ev(tl, "her line runs off the frame", 1.0, .3))
        for t, M, cid, nm in ((tC, MC, "C", "the name bar on the card behind, right, lights"), (tD, MD, "D", "the name bar on the card behind, left, lights")):
            n = card(cid)["name"]; E.append(ev(t, nm, X(cam(t), sp.card_pt(M, ((n[0] + n[2]) / 2, (n[1] + n[3]) / 2))), .4))
    elif shot == "v2-09-01":                                       # the walk: each date catches the light as it is reached
        stops, utah, row, hd = (find(f, k) for k in ("stops", "utah", "row", "hd"))
        da = [sp.card_pt(r["M"], (card(r["card"])["dateAt"][0] + 150, card(r["card"])["dateAt"][1] - 9)) for r in row]
        for k, ts in enumerate(stops):
            t = ts - .18; E.append(ev(t, f"the date {card(row[k]['card'])['date']} catches the light as the walk reaches it", X(cam(t), da[k]), .5))
        E.append(ev(utah - .12, "focus leaves the date for the headline", X(cam(utah - .12), hd[3]), .3))
    elif shot == "v2-09-02":                                       # the page folds its light out; the points fly and land as lights
        when, someone, shares, child, te, tl, Gl, M = (find(f, k) for k in ("when", "someone", "shares", "child", "te", "tl", "G", "M"))
        pc = sp.card_pt(M, (450, 290))
        E.append(ev(0.0, "the page swings in under the view and settles by 1.1 s", X(cam(0.0), pc), .45))
        E.append(ev(when, "warm light gathers on the page", X(cam(when), pc), .35))
        E.append(ev(someone, "the page folds along its middle", X(cam(someone), pc), .6))
        E.append(ev(float(te.min()), "the page folds its light out: points of every colour fly off it", X(cam(float(te.min())), pc), 1.0))
        i = int(np.argmin(tl)); E.append(ev(tl[i], "the first points land as lights in the country", X(cam(tl[i]), Gl[i]), .35))
        E.append(ev(child - .3, "the page lies flat again as the view lifts away", X(cam(child - .3), pc), .3))
    elif shot == "v2-09-03":                                       # the threads leave the page, arrive at the lights, then most dim
        hoping, reach, whos, T = (find(f, k) for k in ("hoping", "reach", "whos", "T")); M = sp.flat(-450, 290, sp.HP); pc = sp.card_pt(M, (450, 290))
        tl0 = hoping + .02; E.append(ev(tl0, "the first threads leave the page", X(cam(tl0), T[0]["P"][0]), .5))
        E.append(ev(reach - .1, "the threads leave the page together, each its own colour", X(cam(reach - .1), pc), 1.0))
        arr = []
        for k, th in enumerate(T):
            lead = k < 5; a = (tl0 + .12 * k) if lead else (reach - .1 + th["t0"] * .55); arr.append((a + th["run"] * (1.7 if lead else 1.0), k))
        a0, k0 = min(arr); E.append(ev(a0, "the first thread reaches its light, which flashes", X(cam(a0), T[k0]["P"][-1]), .45))
        am = sorted(arr)[len(arr) // 2]; E.append(ev(am[0], "most threads have reached their lights", X(cam(am[0]), T[am[1]]["P"][-1]), .3))
        E.append(ev(whos - .05, "most threads dim; their colour stays", X(cam(whos - .05), pc), .3))
    elif shot == "v2-09-04":                                       # her thread dives off the page, rides the country, reaches the window
        one, game, Pt, cum, W3, Lp = (find(f, k) for k in ("one", "game", "Pt", "cum", "W3", "Lp"))
        E.append(ev(one, "one thread turns signal orange and the view dives after it", X(cam(one), sp.at_len(Pt, cum, Lp)[0]), .6))
        M = sp.flat(-450, 290, sp.HP); ts = np.arange(one, game, 1 / FPS)
        corners = [sp.card_pt(M, q) for q in ((0, 0), (900, 0), (900, 580), (0, 580), (450, 290))]
        d = [min(np.linalg.norm(c - cam(t).eye) for c in corners) for t in ts]; i = int(np.argmin(d)); t = ts[i]
        E.append(ev(t, "the page sweeps past close to the lens as the view dives", X(cam(t), corners[4]), min(1, 400 / d[i])))
        E.append(ev(game, "her thread reaches the window, which brightens", X(cam(game), W3), 1.0))
    elif shot == "v2-09-05":                                       # the ride back lands on her bar, which heats
        was, one, bar = (find(f, k) for k in ("was", "one", "bar"))
        E.append(ev(was - .80, "the view climbs off the race toward the page", X(cam(was - .80), bar), .4))
        E.append(ev(was - .40, "the view comes over the page's edge and sees its face", X(cam(was - .40), bar), .5))
        E.append(ev(was + .5, "the ride lands on her bar", X(cam(was + .5), bar), .7))
        E.append(ev(one - .02, "her bar heats from black to signal orange", X(cam(one - .02), bar), .8))
    E = sorted(E)[:6]; assert all(0 <= e[0] <= dur and e[2] is not None for e in E), (shot, E)
    return E


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for shot in sys.argv[2:]:
        E = events(shot); (out / f"{shot}.json").write_text("[\n " + ",\n ".join(json.dumps(e) for e in E) + "\n]\n")
        print(shot); [print("  ", e) for e in E]
