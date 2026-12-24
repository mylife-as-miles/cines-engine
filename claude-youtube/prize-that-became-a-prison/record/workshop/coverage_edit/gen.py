import sys
sys.path.insert(0, "$WORK/coverage_edit")
from data import *
from collections import defaultdict
def f(x):
    return str(int(x)) if abs(x - round(x)) < 1e-9 else f"{x:.1f}"
COV = ["yes", "partly", "planned", "no"]
NAMES = {FN: "Fluorescent Noir", ET: "Evidence Table", VS: "Void Stage", MG: "Motion graphics (full frame)", AR: "Archive (full frame)"}
tot = defaultdict(float); pres = defaultdict(lambda: defaultdict(float)); chc = {}
for ch, rows in B.items():
    c = defaultdict(float); p = defaultdict(float)
    for r in rows:
        assert r[3] in COV and r[2] in NAMES
        tot[r[3]] += r[1]; pres[r[2]][r[3]] += r[1]; c[r[3]] += r[1]; p[r[2]] += r[1]
    chc[ch] = (c, p)
T = sum(tot.values()); assert T == 928
fn = sum(pres[FN].values()); vs = sum(pres[VS].values()); et = sum(pres[ET].values()); mg = sum(pres[MG].values()); ar = sum(pres[AR].values())
o = []
o.append("# The Prize That Became a Prison: coverage map\n")
o.append(f"Of the film's 928 seconds, {f(tot['yes'])} s have a finished frame that can go in as it is, {f(tot['partly'])} s are partly covered (a frame exists but needs a re-render, a closer camera, a graphic or a document on it), {f(tot['planned'])} s wait on the seven stages being built, and {f(tot['no'])} s have no picture yet. "
         f"By presentation the map runs Fluorescent Noir {f(fn)} s ({fn/T*100:.0f} %), Evidence Table {f(et+mg+ar)} s ({(et+mg+ar)/T*100:.0f} %: {f(et)} s on the table, {f(mg)} s of full-frame graphics, {f(ar)} s of archive) and Void Stage {f(vs)} s ({vs/T*100:.0f} %), against targets of 464 / 278 / 186.\n")
o.append("Edited 27 November 2026 from the verified beats of all twelve chapters (184 beats). Coverage: **yes** = a finished frame carries the line as it stands; **partly** = a usable frame exists but something is missing; **planned** = a stage being built will serve it; **no** = nothing exists. Presentation: FN Fluorescent Noir, ET Evidence Table, VS Void Stage, MG full-frame motion graphic, AR full-frame archive (MG and AR count toward the Evidence Table share). One editor's change to the verified beats: Ch 10 'The closed door' is lowered from yes to partly, because it is the same detention_corridor/door frame that Ch 06 rules out (a checker pattern behind the bars; frame opened and confirmed).\n")
o.append("| Presentation | yes | partly | planned | no | Total |\n| --- | --- | --- | --- | --- | --- |")
for k in (FN, ET, MG, AR, VS):
    o.append(f"| {NAMES[k]} | " + " | ".join(f(pres[k][c]) for c in COV) + f" | {f(sum(pres[k].values()))} |")
o.append("| **All** | " + " | ".join(f"**{f(tot[c])}**" for c in COV) + " | **928** |\n")
o.append("| Ch. | Seconds | yes | partly | planned | no | FN / ET / VS in the map | FN / ET / VS in STYLE_PLAN |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
for ch, (c, p) in chc.items():
    o.append(f"| {ch} | {f(sum(c.values()))} | " + " | ".join(f(c[x]) for x in COV) + f" | {f(p[FN])} / {f(p[ET]+p[MG]+p[AR])} / {f(p[VS])} | {PLAN[ch][0]} / {PLAN[ch][1]} / {PLAN[ch][2]} |")
o.append("")
o.append("Seven jobs close most of the gap (seconds overlap between rows):\n")
o.append("| Job | Seconds it unlocks |\n| --- | --- |")
for a, b in [
    ("evidence_table `page` and `pair` plates, plus the document composite", "114.5 (67.5 from S1, already in the archive)"),
    ("Re-render Dawn in the long-sleeved uniform: void_stage `dawn` and `dawn_high`, visiting_room `wide` and `glass`, courtroom `wide` and `dock`", "93"),
    ("inspection_room: pre-discovery layout, `handbags`, `dawn_close`, `empty` in the Ch 05 layout", "53"),
    ("Laptop screen graphics on evidence_table `screen`", "39.5"),
    ("S2 (the 2026 testimony) and the bill page into the archive", "35"),
    ("route_map finished as an animated graphic", "28"),
    ("Calendar 2014 to 2017", "21"),
]:
    o.append(f"| {a} | {b} |")
o.append("")
o.append("## Chapters\n")
for ch, rows in B.items():
    c, p = chc[ch]
    o.append(f"### Ch {ch}: {TITLES[ch]} ({f(sum(c.values()))} s: yes {f(c['yes'])}, partly {f(c['partly'])}, planned {f(c['planned'])}, no {f(c['no'])})\n")
    o.append("| Beat | s | Pres. | Coverage | Covered by | Proposal |\n| --- | --- | --- | --- | --- | --- |")
    for b, s, pr, cv, by, prop in rows:
        assert "|" not in b + by + prop
        o.append(f"| {b} | {f(s)} | {pr} | {cv} | {by} | {prop} |")
    o.append("")
o.append(open("$WORK/coverage_edit/tail.md").read())
open(sys.argv[1], "w").write("\n".join(o))
print(len("\n".join(o)), "chars")
