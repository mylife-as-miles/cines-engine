p='shots.py'; s=open(p).read()
def rep(old,new):
    global s
    assert s.count(old)==1, old[:70]
    s=s.replace(old,new)
rep('''        S(2.9, "3d", "game_table.ring", "Ten plain pawns in a ring under one hanging lamp in black space.", "push 4%"),''',
'''        S(1.7, "3d", "game_table.ring", "Ten plain pawns in a ring under one hanging lamp in black space.", "push 4%"),
        S(1.3, "3d", "game_table.ring", "Insert from the same plate: two pawns close, matte, their lamp shadows long.", "static",
          note="Crop of the 2560x1440 render."),''')
rep('''        S(2.4, "3d", "house_exterior.door", "'Officers will reach that house': the front door, closed, porch light off: the frame chapter 9 opens.", "static",''',
'''        S(1.2, "3d", "desert_road.day_response", "Insert from the same plate: the rear car's light bar, cold white-blue, no one visible.", "static",
          dial={"TIME": "afternoon"}, note="Crop of the 2560x1440 render."),
        S(2.2, "3d", "house_exterior.door", "'Officers will reach that house': the front door, closed, porch light off: the frame chapter 9 opens.", "static",''')
rep('''        S(2.0, "3d", "desert_road.day_response", "Flash-forward''','''        S(1.6, "3d", "desert_road.day_response", "Flash-forward''')
rep('''        S(3.0, "3d", "lake_town.street", "Low down the empty main street''','''        S(2.3, "3d", "lake_town.street", "Low down the empty main street''')
rep('''        S(3.2, "3d", "lake_town.porch", "A family house: the porch light on (cold white), the steps empty.", "push 2%", dial={"TIME": "dusk"},
          note="No claim about how long the light stayed on."),
        S(3.4, "3d", "girl_room.wide", "Her room from the doorway, kept as it was; the window's blue.", "drift left 2%"),
        S(3.2, "3d", "girl_room.cable",''',
'''        S(2.4, "3d", "lake_town.porch", "A family house: the porch light on (cold white), the steps empty.", "push 2%", dial={"TIME": "dusk"},
          note="No claim about how long the light stayed on."),
        S(1.4, "3d", "lake_town.porch", "Insert from the same plate: the porch lamp, cold white, still.", "static", dial={"TIME": "dusk"},
          note="Crop of the 2560x1440 render."),
        S(2.4, "3d", "girl_room.wide", "Her room from the doorway, kept as it was; the window's blue.", "drift left 2%"),
        S(1.5, "3d", "girl_room.wide", "Insert from the same plate: the window's blue over the made bed.", "static", note="Crop of the 2560x1440 render."),
        S(2.6, "3d", "girl_room.cable",''')
rep('''        S(3.6, "doc", "evidence_table.page", "The Justice Department release typeset''','''        S(2.8, "doc", "evidence_table.page", "The Justice Department release typeset''')
rep('''        S(2.8, "3d", "house_exterior.door", "'An older man''','''        S(2.2, "3d", "house_exterior.door", "'An older man''')
rep('''        S(3.0, "doc", "evidence_table.page", "Closer on the same page''','''        S(2.6, "doc", "evidence_table.page", "Closer on the same page''')
rep('''        S(2.8, "doc", "evidence_table.page_foot", "A mark under 'Huntington, Oregon' in the release's words.", "push 2%", words="release text", gfx="records"),
        S(None, "map", None, "A second, cold point appears in eastern Oregon: both ends of the story on one map for the first time.", "pull back 4%",
          words="HUNTINGTON, OREGON", gfx="map"),''',
'''        S(2.6, "doc", "evidence_table.page_foot", "A mark under 'Huntington, Oregon' in the release's words.", "push 2%", words="release text", gfx="records"),
        S(3.0, "map", None, "A second, cold point appears in eastern Oregon: both ends of the story on one map for the first time.", "pull back 4%",
          words="HUNTINGTON, OREGON", gfx="map"),
        S(None, "map", None, "Close on the Oregon point alone in the dark of the map.", "push 3%", gfx="map"),''')
rep('''        S(3.4, "doc", "evidence_table.page", "The page; the only mark''','''        S(2.6, "doc", "evidence_table.page", "The page; the only mark''')
rep('''        S(3.0, "3d", "house_exterior.road_far", "'Traveling to Oregon''','''        S(2.6, "3d", "house_exterior.road_far", "'Traveling to Oregon''')
rep('''        S(None, "map", None, "A thin cold arc draws from the Oregon point to an unnamed point in northern Utah: a plain arc, not a road; no town named.",
          "push 3%", gfx="map", note="No route and no pickup town: the complaint is reported to say Perry, the narration says [home town]."),''',
'''        S(3.0, "map", None, "A thin cold arc draws from the Oregon point to an unnamed point in northern Utah: a plain arc, not a road; no town named.",
          "push 3%", gfx="map", note="No route and no pickup town: the complaint is reported to say Perry, the narration says [home town]."),
        S(None, "map", None, "Close on the arc's Utah end: a plain point, unnamed.", "static", gfx="map"),''')
rep('''        S(4.4, "3d", "girl_room.doorway", "From the hall, her door half open, a line of hall light on the floor.", "static"),
        S(4.4, "3d", "lake_town.porch", "The porch light on at night, the steps empty.", "push 2%", dial=N),''',
'''        S(3.2, "3d", "girl_room.doorway", "From the hall, her door half open, a line of hall light on the floor.", "static"),
        S(3.0, "3d", "lake_town.porch", "The porch light on at night, the steps empty.", "push 2%", dial=N),
        S(3.0, "3d", "lake_town.street", "Insert from the same plate: the last lamps at the end of the street, the lake beyond.", "static",
          dial={"TIME": "dusk"}, note="Crop of the 2560x1440 render."),''')
rep('''        S(2.4, "3d", "canyon_river.road", "End of dusk''','''        S(2.0, "3d", "canyon_river.road", "End of dusk''')
rep('''        S(2.0, "3d", "canyon_river.away", "Long lens''','''        S(1.4, "3d", "canyon_river.road", "Insert from the same plate: the guardrail and the black river below it.", "static",
          note="Crop of the 2560x1440 render."),
        S(1.6, "3d", "canyon_river.away", "Long lens''')
rep('''        S(2.8, "3d", "desert_road.night_away", "'The vehicle continued toward Oregon': low on the centre line, one pair of dull tail lights small in the dark.",
          "push 2%", dial=N),''',
'''        S(2.2, "3d", "desert_road.night_away", "'The vehicle continued toward Oregon': low on the centre line, one pair of dull tail lights small in the dark.",
          "push 2%", dial=N),
        S(1.3, "3d", "desert_road.night_away", "Insert from the same plate: the tail lights alone, dull and small.", "static", dial=N,
          note="Crop of the 2560x1440 render."),''')
rep('''        S(3.0, "map", None, "The plain arc runs on west''','''        S(2.8, "map", None, "The plain arc runs on west''')
rep('''        S(3.8, "3d", "house_exterior.approach", "Porch, the closed door, the small basement window at ground level, dark.", "push 3%", dial=N0),
        S(3.6, "3d", "house_exterior.window",''',
'''        S(3.0, "3d", "house_exterior.approach", "Porch, the closed door, the small basement window at ground level, dark.", "push 3%", dial=N0),
        S(2.2, "3d", "house_exterior.door", "'Not allowed to leave': the front door, closed.", "static", dial=N),
        S(2.8, "3d", "house_exterior.window",''')
open(p,'w').write(s)
b=open('build.py').read()
def brep(old,new):
    global b
    assert b.count(old)==1, old[:70]
    b=b.replace(old,new)
brep('''    "Cut rate: the cold open now runs 31 cuts in 71 s (about 26 a minute) and chapter 02 about 20 a minute, against the references' 41-44 in the fastest minute. Go faster with more inserts from the same plates?",''',
'''    "Cut rate: the cold open runs {cold_cuts} cuts in {cold_len:.0f} s and the first three minutes {first3} cuts ({m0}, {m1} and {m2} a minute), about twice the treatments' rate but under the references' 41-44 in the fastest minute. Go faster with more inserts from the same plates?",''')
brep('''for i, q in enumerate(OPEN, 1):
    A(f"{i}. {q}")''','''for i, q in enumerate(OPEN, 1):
    A(f"{i}. " + q.format(cold_cuts=cold_cuts, cold_len=cold_len, first3=first3, m0=per_min[0], m1=per_min[1], m2=per_min[2]))''')
brep('''Plates used for inserts (call_room.listen, call_room.over, desert_road.stop) render at 2560x1440."''',
'''Plates cut as inserts render at 2560x1440: call_room.listen, call_room.over, game_table.ring, desert_road.day_response, desert_road.night_away, desert_road.stop, lake_town.porch (dusk), lake_town.street (dusk), girl_room.wide, canyon_river.road."''')
open('build.py','w').write(b)
print("patched")
