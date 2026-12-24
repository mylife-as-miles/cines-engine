"""docs_after.py: what the two fresh reviews of 23 December 2026 changed, written into the documents that docs_final.py has just brought up to date.
   python3 -I docs_after.py [DIR]      (DIR: where docs_final.py wrote them; default: the project's design folder)"""
import json, sys
from pathlib import Path
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); D = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "design"
E = json.loads((R / "design/edit/EDL_v2.json").read_text()); S = {s["id"]: s for s in E["shots"]}


def f(x): x = round(x, 1); return f"{int(x // 60)}:{x % 60:04.1f}"
def at(i): return f"({f(S[i]['start'])}) | {S[i]['duration']:.1f}"


def one(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:90]); return t.replace(a, b)


def row(t, start, new):
    k = [l for l in t.split("\n") if l.startswith(start)]; assert len(k) == 1, (len(k), start); return t.replace(k[0], new)


# ------------------------------------------------------------------ decisions
t = (D / "DECISIONS.md").read_text()
t = one(t, "over the leaves behind her, the girl's room and a loose charging cable", "over the girl's room, the leaves behind her mother and a loose charging cable")
t = one(t, "The road sign and the main street of Huntington (03-02b, 08-03).", "The road sign at the edge of Huntington (03-02b).")
t = one(t, "from the street picture a shop is cropped out that has nothing to do with the case.",
        "KUTV's picture of the town's main street was taken out again, because no crop of it is free of a stranger's home or shop that a viewer would take for the house.")
t = one(t, "| Voice | Working narration:", "| Two fresh reviews of the finished cut (23 Dec 2026) | Two reviewers who had not worked on the film looked at one half each. **Out:** the tree under the first words of the girl's mother (her voice now begins on her daughter's room, 02-11c), the empty desk at dawn (02-13), the third cellar picture in twenty seconds (07-06), the real street (08-03: our own house in the afternoon sun stands there). **Closer:** both releases (03-01, 04-02), with one line marked in each: \"he allegedly met a Utah minor online in May 2025\" and the FBI office's sentence. Never a mark on the name. **Seen instead of a blank screen:** a thin pale line that moves like a voice on the laptop of the call (01-04, 07-09); the call itself is never shown. **Colour:** more light at dawn, dry hills along the river (03-05), a dark van at the arrest (08-08), a lamp and no fire behind the cellar window (05-05, 07-08), dark hair for our picture of the other player's mother, as in the news. **Headlines:** even word spaces (06-05, 06-06, 09-05). |\n| Voice | Working narration:")
(D / "DECISIONS.md").write_text(t)

# ------------------------------------------------------------------ fact check
t = (D / "FACTCHECK_V2.md").read_text()
t = one(t, "| 03.01, 08.02 | The road sign \"Entering Huntington\" and the main street of the town in KUTV's report of 10 November (pictures: KBOI, 2 November 2026)", "| 03.01 | The road sign \"Entering Huntington\" in KUTV's report of 10 November (pictures: KBOI, 2 November 2026)")
t = one(t, "In the street a shop with no link to the case stood in the picture and would have been taken for the house: cropped out. The real house cannot be made out in it", "The main street in the same report is not used: a shop and a home with no link to the case stand in it and would have been taken for the house")
(D / "FACTCHECK_V2.md").write_text(t)

# ------------------------------------------------------------------ shot plan
t = (D / "SHOTPLAN_V2.md").read_text()
t = one(t, "The girl's mother is heard, never shown (02-11b to 02-11e).", "The girl's mother is heard, never shown (02-11c to 02-11e).")
t = one(t, "The town of Huntington is seen in its road sign and its main street (03-02b, 08-03), never the real house.", "The town of Huntington is seen in its road sign (03-02b), never the real house.")
OUT = "| Taken out on 23 Dec 2026 after a fresh review: "
t = row(t, "| v2-02-11b | 02.07r |", "| ~~v2-02-11b~~ | 02.07r | | | real footage: the author's clip of the girl's mother | Leaves and a trunk behind her. | | " + OUT + "a tree out of focus was a weak first picture for her voice. 02-11c now begins with her. |")
t = row(t, "| v2-02-13 | 02.08 |", "| ~~v2-02-13~~ | 02.08 | | | `girl_room.window` TIME=dawn JACKET=0 | Her window from inside at dawn. | | " + OUT + "the dark phone (02-12) holds to the end of the chapter instead. |")
t = row(t, "| v2-07-06 | 07.04 |", "| ~~v2-07-06~~ | 07.04 | | | `basement_room.call_wide` | Wider on her end. | | " + OUT + "the third picture of the cellar in twenty seconds. 07-05 runs longer. |")
t = row(t, "| v2-08-03 | 08.02 |", f"| v2-08-03 | 08.02 | {at('v2-08-03')} | `house_exterior.approach` TIME=afternoon | Our own house in the low sun of the afternoon, dry grass in front, no car and nobody. | push |  | Since 23 Dec 2026. KUTV's picture of the real main street stood here for some hours; a stranger's home in it could have been taken for the house. |")
t = one(t, "| New. As 02-11b. |", "| New. Her face and the girl's photographs in the clip stay out. |")
(D / "SHOTPLAN_V2.md").write_text(t)
print("documents brought up to the reviews' changes")
