"""The serious pass (22 Dec): new pictures in the plan and how their light plays. Run from the project root; can be run again."""
import json
S="$WORK/"
f="design/shotplan_v2.json"; p=json.load(open(f)); L={s["id"]:s for s in p["shots"]}; o=json.load(open("design/edit/overrides_v2.json"))
def shot(i,stage,cam,see,move="push 3%",note=None,**k):
    L["v2-"+i].update({"kind":"3d","stage":stage,"cam":cam,"gfx":None,"over":None,"see":see,"move":move,"words":None,"note":note,**k}); o.pop("v2-"+i,None); p["plates"]["v2-"+i]=f"{stage}/final_{cam}"
P=lambda st,n: f"out/stages/{st}/color_{n}.png"
FLICK=lambda st,n,ph=0.0: {"base":P(st,n),"pulse":[{"file":P(st,n+"_s_teal"),"every":1.9,"first":-1.0+ph,"up":.18,"len":.75,"down":.45},{"file":P(st,n+"_s_violet"),"every":2.3,"first":-0.35+ph,"up":.15,"len":.5,"down":.5,"gain":.9},{"file":P(st,n+"_s_red"),"every":3.1,"first":.55+ph,"up":.07,"len":.28,"down":.35,"gain":.8}]}
shot("01-02","basement_room","play_night","Night in the cellar: she sits with her back to us, the light of a game we do not see runs over the wall, her hood and the floor.")
o["v2-01-02"]={"play":FLICK("basement_room","play_night")}
shot("01-04","call_room","over","Over the agent's shoulder: a blank screen glowing in her orange. The call.")
shot("01-05","basement_room","call_lit","The girl in the cellar from behind, an orange edge of light at her hands: the call.")
shot("01-06","gamer_room","parent_call","The other player's mother at the kitchen table from behind, the phone leaning beside her glows orange.")
shot("01-07","gamer_room","game_light","The other player's room at night, nobody in it: the light of the same game over an empty chair and a headset.")
o["v2-01-07"]={"play":FLICK("gamer_room","game_light",.4)}
shot("01-08","call_room","blinds","From the dark corridor through the blinds: the agents at the table in lamp light.","push 2%")
shot("01-09","girl_room","phone_quilt","Her phone on her own quilt, seen from above.","push 2%")
shot("01-10","basement_room","phone_dark","The other phone on the rough blanket lights up.","push 2%")
o["v2-01-10"]={"reveal":{"file":P("basement_room","phone_lit"),"wipe":False,"t0":.25,"dur":.35}}
shot("02-03","girl_room","wide_night","Her room at night: the desk lamp is on, nobody is there.")
shot("02-04","night_table","clock","The clock on her mother's night table: 9:44, and her orange leaks out from under the phone; 9:52, it goes out; the lamp goes off; 10:37.","push 5%")
K=lambda at,n: {"at":at,"file":P("night_table",n)}
o["v2-02-04"]={"play":[K("02.03","clock_944"),K("02.03+1.30","clock_944"),K("02.03+1.55","clock_944_signal"),K("02.04+0.50","clock_944_signal"),K("02.04+0.54","clock_952_signal"),K("02.04+2.58","clock_952_signal"),K("02.04+2.85","clock_952"),K("02.04+3.92","clock_952"),K("02.04+4.04","clock_1037")]}
o["v2-02-05"]={"drop":True}
shot("02-06","tower","night","A cell tower at night; its lamp lights once in her orange: data on that line.","push 2%")
o["v2-02-06"]={"play":[{"at":"02.04+5.80","file":P("tower","night")},{"at":"02.04+5.92","file":P("tower","night_on")},{"at":"02.04+6.85","file":P("tower","night_on")},{"at":"02.04+7.4","file":P("tower","night")}]}
L["v2-02-10"]["see"]="The sheriff's car has stopped at the house, its light turns slowly over the road and the garage."
o["v2-02-10"]={"play":{"base":P("lake_town","driveway_dawn_car1"),"pulse":[{"file":P("lake_town","driveway_dawn_car1_red"),"every":1.3,"first":.1,"up":.1,"len":.12,"down":.38},{"file":P("lake_town","driveway_dawn_car1_blue"),"every":1.3,"first":.75,"up":.1,"len":.12,"down":.38}]}}
shot("02-12","night_seat","seat","A phone on the seat of a car at night; road lamps pass over it.","push 3%")
o["v2-02-12"]={"play":{"files":"out/stages/night_seat/color_seat_s%02d.png","n":12,"t0":0.0,"t1":1.15,"loop":1.25},"shake":{"px":2.6,"hz":5}}
o["v2-04-01"]={"play":{"files":"out/stages/lake_town/color_year_aug_s%02d.png","n":12,"t0":0.05,"t1":2.05}}
o["v2-04-04"]={"play":{"files":"out/stages/lake_town/color_year_may_s%02d.png","n":10,"t0":0.1,"t1":1.8}}
o["v2-04-03"]={"air":{"kind":"snow","lamps":[{"xy":[0.44,0.72],"z":13,"gain":1.5,"reach":3.2}]}}
shot("04-05","lake_town","vigil_people","People at the vigil from behind, dark, candle light on the edges of hair and shoulders.")
shot("04-06","girl_room","wide_night_off","Her room a year later: moonlight, the lamp is off.")
shot("05-02","basement_room","phone_low","The other phone on the blanket, low, the cellar dark behind it; it lights up.","push 3%")
o["v2-05-02"]={"reveal":{"file":P("basement_room","phone_low_lit"),"wipe":False,"at":"05.01+3.94","dur":.35}}
shot("05-05","hall_router","door","A router in a narrow hall, behind it the bolted cellar door with her orange light under it; the lamps go dark.","push 3%")
o["v2-05-05"]={"play":[{"at":"05.03+2.36","file":P("hall_router","door")},{"at":"05.03+2.56","file":P("hall_router","door_off")}]}
shot("05-08","game_table","round","Ten dark figures round a table that glows from below; one after the other comes out of the dark.","push 3%")
o["v2-05-08"]={"play":[{"t0":0.0,"file":P("game_table","round_s0")},{"t0":.35,"file":P("game_table","round_s1")},{"t0":1.2,"file":P("game_table","round_s1")},{"t0":1.6,"file":P("game_table","round_s2")},{"t0":2.3,"file":P("game_table","round_s2")},{"t0":2.7,"file":P("game_table","round_s3")}]}
o["v2-05-09"]={"play":[{"at":"05.05+2.70","file":P("game_table","shadow_off")},{"at":"05.05+3.05","file":P("game_table","shadow")}]}
shot("05-13","gamer_room","desk_switch","The other player's desk: the game's light goes off, the phone lights up in her orange.","push 3%")
o["v2-05-13"]={"play":[{"at":"05.07+1.85","file":P("gamer_room","desk_switch")},{"at":"05.07+2.1","file":P("gamer_room","desk_switch_lit")}]}
shot("06-08","gamer_room","ear","The other player's mother, close from behind, the phone at her ear.")
shot("06-09","call_room","desk_phone","An old desk telephone; its line lamp lights.","push 2%")
o["v2-06-09"]={"reveal":{"file":P("call_room","desk_phone_lit"),"wipe":False,"at":"06.05+4.95","dur":.1}}
shot("07-02","hall_router","gap","The bottom of the bolted cellar door: a line of orange light on the floor.","push 4%")
shot("07-04","basement_room","call_close","Close over her shoulder: two hands, a blank glowing screen.")
shot("08-05","desert_road","patrol_dusk","The patrol car at dusk from behind: a warm window, a shape under a blanket.","push 3%")
o["v2-08-05"]={"play":{"base":P("desert_road","patrol_dusk"),"pulse":[{"file":P("desert_road","patrol_dusk_red"),"every":1.5,"first":.2,"up":.12,"len":.12,"down":.42},{"file":P("desert_road","patrol_dusk_blue"),"every":1.5,"first":.95,"up":.12,"len":.12,"down":.42}]}}
shot("08-06","safe_room","night","A hospital room at night: one warm lamp, a soft shadow on the curtain.","push 2%")
L["v2-09-02"].update({"see":"The night full of lit windows; a cold light goes from window to window, people passing a story on; far away one lights up in orange.","gfx":"windows","note":"One take through 'reached the family'."})
o["v2-09-02"]={"kind":"clip","clip":"out/gfx3/v2-09-02.mp4","plate":None,"gfx":None,"mode":None,"move":None,"plan":None}
o["v2-09-03"]={"drop":True}
shot("09-04","gamer_room","table","The phone on the other family's table, glowing.","push 3%",**{"line":"09.03","from":0.5227})
o["v2-09-05"]={"kind":"clip","clip":"out/gfx3/v2-09-05.mp4","plate":None,"gfx":None,"mode":None,"move":None,"plan":None}
o["v2-06-05"]={"kind":"clip","clip":"out/gfx3/v2-06-05.mp4","plate":None,"gfx":None,"mode":None,"move":None,"plan":None}
# ---- second part: after the list of what is not serious enough
RB=lambda st,n,first=.2: {"play":{"base":P(st,n),"pulse":[{"file":P(st,n+"_red"),"every":1.5,"first":first,"up":.12,"len":.12,"down":.42},{"file":P(st,n+"_blue"),"every":1.5,"first":first+.75,"up":.12,"len":.12,"down":.42}]}}
for i in ("05-07","08-08"): L["v2-"+i]["words"]=None; o.pop("v2-"+i,None)          # no standing letters where the voice says the words
o["v2-08-07"]=RB("desert_road","stop_bar",.35); o["v2-08-08"]=RB("desert_road","stop",.1)
shot("03-08","house_exterior","door_lock","The lock and the handle of the red door in the dark.","push 3%")
shot("06-03","house_exterior","door_lock","The lock of the red door, closer.","push 4%")
for i in ("03-01","04-02"): L["v2-"+i]["cam"]="page"; p["plates"]["v2-"+i]="evidence_table/final_page"
o["v2-06-04"]={"play":[{"at":"06.02+0.48","file":P("gamer_room","table_dark")},{"at":"06.02+0.75","file":P("gamer_room","table")}]}
o["v2-09-04"]={"play":[{"t0":.35,"file":P("gamer_room","table_dark")},{"t0":.65,"file":P("gamer_room","table")}]}
o["v2-03-03"]={"kind":"clip","clip":"out/gfx3/v2-03-03.mp4","plate":None,"gfx":None,"mode":None,"move":None,"plan":None}
L["v2-03-03"]["see"]="From the lamps of a small town the camera rises until all of Oregon lies below it: HUNTINGTON, then OREGON, as the voice says them."
# ---- third part: the lines about the game, in the film's own invented game world (scenes/stages/lantern.py): a lamp is a voice
def after(i,new,line,a,b):                                   # a new shot behind shot i, which ends where the new one begins
    if "v2-"+new not in L:
        k=next(n for n,x in enumerate(p["shots"]) if x["id"]=="v2-"+i); p["shots"].insert(k+1,{**L["v2-"+i],"id":"v2-"+new}); L["v2-"+new]=p["shots"][k+1]
    L["v2-"+i]["to"]=a; L["v2-"+new].update({"line":line,"from":a,"to":b})
end=lambda i: L["v2-"+i]["to"]
E12=L["v2-01-02b"]["to"] if "v2-01-02b" in L else end("01-02"); E58=L["v2-05-08b"]["to"] if "v2-05-08b" in L else end("05-08")
after("01-02","01-02b",L["v2-01-02"]["line"],.8784,E12); after("05-08","05-08b",L["v2-05-08"]["line"],1.1923,E58)
shot("01-02b","lantern","two","The game: two of a night freighter's crew face to face before a window full of night, one lamp orange, one ice blue.","push 3%")
shot("01-07","lantern","window","The two lamps from behind, small, before the great window and the edge of a world.","push 3%")
shot("05-07","basement_room","play_night","Night in the cellar: she sits with her back to us, the light of the game runs over the wall.","push 3%")
o["v2-05-07"]={"play":FLICK("basement_room","play_night",.5)}
shot("05-08","lantern","corridor","The same back in the game: the orange lamp, alone in a long dark passage.","push 4%")
shot("05-08b","lantern","meet","The crew round the plotting table; one lamp after the other burns up.","push 3%")
SAY=lambda c,ts: {"play":{"base":P("lantern",c),"pulse":[{"file":P("lantern",c+"_"+k),"every":60,"first":t,"up":.10,"len":n,"down":.30} for k,t,n in ts]}}
o["v2-05-08b"]=SAY("meet",(("a",.20,.32),("c",.78,.30),("b",1.36,.40)))
shot("05-09","lantern","suspect","Three of them in a row; the lamp in the middle goes dark.","push 3%")
o["v2-05-09"]={"play":[{"at":"05.05+2.80","file":P("lantern","suspect")},{"at":"05.05+2.92","file":P("lantern","suspect_dark")},{"at":"05.05+3.00","file":P("lantern","suspect_dark")},{"at":"05.05+3.05","file":P("lantern","suspect")},{"at":"05.05+3.16","file":P("lantern","suspect")},{"at":"05.05+3.26","file":P("lantern","suspect_dark")}]}
shot("05-10","lantern","talk","Three lamps in the dark, seen past the orange one: one after the other burns up as it speaks.","push 3%")
o["v2-05-10"]=SAY("talk",(("a",.35,.40),("b",1.05,.36),("c",1.72,.45)))
shot("05-11","lantern","close","Her lamp, close; far behind it in the dark another one comes on, blue.","push 3%")
o["v2-05-11"]={"play":[{"t0":.35,"file":P("lantern","close_alone")},{"t0":.95,"file":P("lantern","close")}]}
shot("05-12","lantern","two","The two face to face before the window.","push 4%")
N=lambda t,n="",**k: {**({"t0":t} if not isinstance(t,str) else {"at":t}),"file":P("basement_room","play_night"+n)}
shot("05-13","basement_room","play_night","The same cellar: the game's colours go out, and her orange takes their place.","push 3%")
o["v2-05-13"]={"play":[N(0.0,"_s_teal"),N(.55,"_s_violet"),N(.80,"_s_violet"),N(1.05,"_s_teal"),N(1.30,"_s_red"),N("05.07+1.45"),N("05.07+1.78"),N("05.07+2.10","_s_signal")]}
shot("07-02","lantern","close_alone","One lamp in the dark, and nobody to be seen behind it.","push 3%")
shot("07-04","basement_room","call_lit","The girl from behind, the orange light of the call at her hands.")
shot("05-05","house_exterior","window_amber1","The low window of the cellar, orange behind it; the light goes out.","push 3%")
o["v2-05-05"]={"play":[{"at":"05.03+2.30","file":P("house_exterior","window_amber1")},{"at":"05.03+2.50","file":P("house_exterior","window_amber1_dark")}]}
shot("04-05","lake_town","vigil_night","The vigil: candles in the dark before the lake.")
# ---- fourth part (22 Dec, 18:50): the message crosses the dark country; the roads of that evening in deep dusk, police lights turning (scenes/stages/desert_late.py)
L["v2-08-01"].update({"kind":"gfx","see":"Night over the country between the two states: one orange light crosses it and comes to rest at a small town.","gfx":"passed","words":None,"note":"The message travels, not a road: no route is drawn."})
o["v2-08-01"]={"kind":"clip","clip":"out/gfx3/v2-08-01.mp4","plate":None,"gfx":None,"mode":None,"move":None,"plan":None}; o["v2-08-02"]={"drop":True}
L["v2-08-01"]["to"]=1.1407
shot("08-03","desert_road","late_response","Deep dusk on the desert highway: two patrol cars from behind on their way, their lights turning.","push 4%")
o["v2-08-03"]=RB("desert_road","late_response",.15)
shot("08-07","desert_road","late_bar","The light bar of a patrol car, close, against the last light of the evening.","push 3%"); o["v2-08-07"]=RB("desert_road","late_bar",.35)
shot("08-08","desert_road","late_stop","The traffic stop at dusk: a dark car on the shoulder, the patrol car behind it, nobody to be seen.","push 2%"); o["v2-08-08"]=RB("desert_road","late_stop",.1)
# ---- fifth part (22 Dec, 19:45): the other phone told in real places, no glass signs over it: the phone lies dark, the tower stays dark, the phone lights at "Wi-Fi"
p["plates"]["v2-03-09"]="house_exterior/final_window_amber1_dark"
shot("05-02","basement_room","phone_low","The other phone on the blanket, seen from low down, dark.","push 3%")
shot("05-03","tower","head","The head of the cell tower before moonlit cloud; its lamp stays dark: no service.","push 3%")
shot("05-04","basement_room","phone_low","The other phone from low down: it lights up in her orange. Wi-Fi.","push 3%")
o["v2-05-04"]={"reveal":{"file":P("basement_room","phone_low_lit"),"wipe":False,"at":"05.02+3.46","dur":.3}}
# silence after the heaviest lines (22 Dec, evening: serious): the picture stays, the music comes up
HOLDS={k:round(n/24,6) for k,n in {"02.02":17,"02.05":26,"03.03":14,"04.04":17,"07.02":12,"07.06":17}.items()}; p["holds"]={**p.get("holds",{}),**HOLDS}
open(f,"w").write(json.dumps(p,indent=1,ensure_ascii=False)+"\n"); open("design/edit/overrides_v2.json","w").write(json.dumps(dict(sorted(o.items())),indent=1,ensure_ascii=False)+"\n")
