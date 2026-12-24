import os
p=os.environ["S"]+"/dev/scenes/stages/lake_town.py"
s=open(p).read()
if "YEAR = {" in s: raise SystemExit("already patched")
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
rep('''    "drone": dict(aerial.CAMERA, exposure=-0.45, time="dawn", beat="v2-02-11"),
}
''','''    "drone": dict(aerial.CAMERA, exposure=-0.45, time="dawn", beat="v2-02-11"),
}
# her house in three seasons (lake_town_year.py): the porch camera to the pixel, and her window alone; the name carries the season
CAMERAS.update({
    "year_dec_window": _cam((9.0, -14.0, 3.50), -18.43, 97, pitch=6.10, shift_y=0.0, focus_m=15.9, fstop=2.8, exposure=-0.20, time="dec", beat="v2-04-03"),
    "year_dec": dict(CAMERAS["porch"], time="dec", beat="v2-04-03"),
    "year_aug": dict(CAMERAS["porch"], time="aug", beat="v2-04-01"),
    "year_may": dict(CAMERAS["porch"], time="may", beat="v2-04-04"),
})
''')
rep('''    "drone": ("aerial", "quad", "range", "sky_lights"),
}
''','''    "drone": ("aerial", "quad", "range", "sky_lights"),
    "year_dec_window": ("house", "snow", "sky_lights"),
    "year_dec": ("house", "snow", "near", "streets", "homes", "trees", "sky_lights"),
    "year_aug": ("house", "near", "streets", "homes", "trees", "range", "sky_lights", "year"),
    "year_may": ("house", "near", "streets", "homes", "trees", "range", "sky_lights", "year"),
}
YEAR = {n for n in SHOW if n.startswith("year_")}
''')
rep('''    "vigil": {}, "drone": {},
}
''','''    "vigil": {}, "drone": {},
    "year_dec_window": dict(room=0.0, front=0.0, porch=0.0), "year_dec": dict(room=0.0, front=0.0), "year_aug": dict(room=0.0, front=0.0), "year_may": dict(room=0.0, front=0.0),
}
''')
rep('''    return {_BASE[n] for n in asked() if n in _BASE} or set(SHOW)
''','''    return {_BASE[n] for n in asked() if n in _BASE} or set(SHOW) - YEAR
''')
rep('''    if cfg.get("time") != TIME:
''','''    if cfg.get("time") != TIME and name not in YEAR:
''')
rep('''ALL = set().union(*SHOW.values()) | {"word"}


def _pre(scene, *_):
    if scene.world is not None and not scene.world.get("lake_sky"):
        mt.build_world(scene.world, TIME)
        scene.world["lake_sky"] = True
''','''ALL = set().union(*SHOW.values()) | {"word"}
SEASON = []                       # [name] once lake_town_year has built the set


def _pre(scene, *_):
    if scene.world is not None and not scene.world.get("lake_sky"):
        if SEASON:
            import lake_town_year
            lake_town_year.world(scene.world, SEASON[0])
        else:
            mt.build_world(scene.world, TIME)
        scene.world["lake_sky"] = True
''')
rep('''    want = wanted()
    g.LIGHTS.clear()
    g.HALOS.clear()
''','''    want = wanted()
    g.LIGHTS.clear()
    g.HALOS.clear()
    SEASON.clear()
    if want & YEAR:
        import lake_town_year
        seasons = {CAMERAS[n]["time"] for n in want}
        if want - YEAR or len(seasons) > 1:
            raise ValueError(f"lake_town: one season at a time, not {sorted(want)}")
        SEASON[:] = seasons
        lake_town_year.build(SEASON[0], sorted(want), sys.modules[__name__])
        return
''')
open(p,"w").write(s); print("patched")
