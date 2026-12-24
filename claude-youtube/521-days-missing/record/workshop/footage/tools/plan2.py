"""Second set of real voices and real pictures (23 Dec 2026): run once."""
import json, fcntl
R = "/home/user/cines-engine/claude-youtube/521-days-missing/"; F = 24.0
T = R + "audio/vo/timing_v2.json"; P = R + "design/shotplan_v2.json"
t = json.load(open(T)); ids = [x["id"] for x in t]
assert "06.04r" not in ids and "08.01r" not in ids, "already done"
def line(i, text, f, pause): return {"id": i, "t0": 0, "dur": round(f / F, 6), "pause_after": round(pause / F, 6), "words": len(text.split()), "text": text, "real": True}
new = {
 "06.04r": line("06.04r", "After she told me how she was on the news, I immediately went to my mom and told her everything.", 126, 12),
 "08.01r": line("08.01r", "And she told me that she was going to give me a call once he was out of the home. And she did just that.", 132, 12),
 "08.02r": line("08.02r", "I was on the video chat with her when I told her to face those basement stairs and run up them and down that hallway and grab that front door because that was her freedom.", 190, 14),
 "08.04r": line("08.04r", "I am so proud of how brave she was to trust me and my mom to get her out of that horrible situation.", 177, 15),
}
t = [new.get(x["id"], x) for x in t] + [new["06.04r"], new["08.01r"]]
t.sort(key=lambda x: x["id"])
json.dump(t, open(T, "w"), indent=1, ensure_ascii=False)
D = {x["id"]: x["dur"] for x in t}
fr = lambda i, f: round(f / F / D[i], 6)
p = json.load(open(P)); S = p["shots"]; ix = {s["id"]: k for k, s in enumerate(S)}
def real(i, ln, a, b, see, note): return {"id": i, "line": ln, "from": a, "to": b, "kind": "gfx", "stage": None, "cam": None, "dial": {}, "gfx": None, "over": None, "see": see, "move": "static", "words": None, "hero": False, "note": note}
s = {x["id"]: x for x in S}
# 3: the town's own road sign, then the map
a = s["v2-03-03"]["from"]; b = round(a + 54 / F / D["03.01"], 6)
sign = real("v2-03-02b", "03.01", a, b, "Real footage: the road sign at the edge of the town, yellow trees behind it.", "KUTV, 10 Nov 2026. The station's banner is cropped away; never the house.")
s["v2-03-03"]["from"] = b
s["v2-03-03"]["see"] = "The map rises over Oregon: its border lights up, then its name, as the voice says it."
# 5-08: the real game
s["v2-05-08"].update(stage=None, cam=None, see="Real footage: the game's start screen on the player's own laptop, his hand beside it. No face, no player name.", note="KOAA, Nov 2026. He is 16: heard in the film, never shown or named.")
# 6: the player's own words, then his mother
x = [real("v2-06-06b", "06.04r", 0, fr("06.04r", 57), "Real footage: the player with the laptop, the game on its screen. His face is out of the frame.", "KOAA, Nov 2026. His voice from KUTV, 11 Nov 2026.")]
s["v2-06-07"].update({"line": "06.04r", "from": fr("06.04r", 57), "to": fr("06.04r", 138)})
ear = {"id": "v2-06-07a", "line": "06.05", "from": 0.0, "to": 1.110619, "kind": "3d", "stage": "gamer_room", "cam": "ear", "dial": {}, "gfx": None, "over": None, "see": "The other player's mother, close from behind, the phone at her ear.", "move": "push 3%", "words": None, "hero": False, "note": None}
s["v2-06-08"].update(kind="gfx", stage=None, cam=None, see="Real footage: the other player's mother at her laptop, from the side.", note="KOAA, Nov 2026.")
# 8: her call, the way up the stairs
y = [real("v2-08-01b", "08.01r", 0, fr("08.01r", 96), "Real footage: the other player's mother tells what the two of them had agreed.", "KUTV, 11 Nov 2026. Cropped to her alone."),
     {"id": "v2-08-01c", "line": "08.01r", "from": fr("08.01r", 96), "to": fr("08.01r", 144), "kind": "3d", "stage": "gamer_room", "cam": "table", "dial": {}, "gfx": None, "over": None, "see": "The phone on the other family's table lights up.", "move": "push 2%", "words": None, "hero": False, "note": "'And she did just that.'"}]
s["v2-08-03"]["see"] = "Late afternoon on the desert highway: two patrol cars from behind on their way, their lights turning."
s["v2-08-03b"].update({"from": 0, "to": fr("08.02r", 43), "see": "Real footage: the other player's mother at her laptop, from the front.", "note": "KOAA, Nov 2026."})
z = real("v2-08-03c", "08.02r", fr("08.02r", 43), fr("08.02r", 147), "Real footage: she tells how she led the girl to the front door.", "NBC News report. The picture leaves her for our own front door on the words 'that front door'.")
s["v2-08-04"]["from"] = round(-57 / F / D["08.03"], 6)
s["v2-08-06b"]["to"] = fr("08.04r", 192)
s["v2-04-05"]["see"] = s["v2-04-05"]["see"].replace("before the lake", "in a park").replace("by the lake", "in a park")
out = []
for q in S:
    if q["id"] == "v2-03-03": out.append(sign)
    if q["id"] == "v2-06-07": out += x
    out.append(q)
    if q["id"] == "v2-06-07": out.append(ear)
    if q["id"] == "v2-08-01": out += y
    if q["id"] == "v2-08-03b": out.append(z)
p["shots"] = out
pl = p["plates"]; pl["v2-06-07a"] = "gamer_room/final_ear"; pl["v2-08-01c"] = "gamer_room/final_table"
for k in ("v2-06-08", "v2-05-08"): pl.pop(k, None)
json.dump(p, open(P, "w"), indent=1, ensure_ascii=False)
O = R + "design/edit/overrides_v2.json"
import os
lk = None
o = json.load(open(O))
clip = lambda i: {"kind": "clip", "clip": f"out/footage/{i}.mp4", "plate": None, "gfx": None, "mode": None, "move": None, "plan": None}
for i in ("v2-03-02b", "v2-05-08", "v2-06-06b", "v2-06-08", "v2-08-01b", "v2-08-03b", "v2-08-03c"): o[i] = clip(i)
o["v2-03-03"]["in"] = 2.25
o["v2-06-07a"] = {"move": {"push": 4.5, "drift": 1.2}, "c": [0.5, 0.45]}
o["v2-08-01c"] = {"play": [{"at": "08.01r+4.1", "file": "out/stages/gamer_room/color_table_dark.png"}, {"at": "08.01r+4.28", "file": "out/stages/gamer_room/color_table.png"}]}
json.dump(o, open(O, "w"), indent=1, ensure_ascii=False)
print("ok", len(out), "shots")
