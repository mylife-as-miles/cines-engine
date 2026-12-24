"""Writes design/edit/cut.json (the animatic's cut plan) once: the voice segments are taken verbatim from
SCRIPT_V2.md's VOICE sections, the holds and the shot list are written here. After this, cut.json is the source."""
import json
import re

ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
src = open(f"{ROOT}/design/script/SCRIPT_V2.md").read()
parts = re.split(r"\n## (\d\d) · ([^\n]+)", src)
PARAS, TITLES = {}, {}
for i in range(1, len(parts) - 2, 3):
    n, title, body = parts[i], parts[i + 1], parts[i + 2]
    if "**VOICE" not in body:
        continue
    v = body.split("**VOICE")[1].split("**DIRECTION**")[0].split("\n", 1)[1]
    ps = [p.strip().replace("\n", " ") for p in v.split("\n\n") if p.strip()]
    out = []
    for p in ps:
        t = re.sub(r"\*\(.*?\)\*", "", p).strip()
        if t:
            out.append(t)
    PARAS[n] = out
    TITLES[n] = re.sub(r"\s*\(.*\)$", "", title).strip()

RATES = {"00": 160, "01": 158, "02": 158, "03": 155, "04": 155, "05": 152, "06": 150, "07": 132, "08": 126, "09": 124}


def V(n, plan):
    """plan: a list of ints (paragraph numbers, 1-based) and holds ('id', seconds, note)."""
    segs = []
    for p in plan:
        if isinstance(p, int):
            segs.append({"id": f"{n}.{p:02d}", "text": PARAS[n][p - 1]})
        else:
            segs.append({"id": f"{n}.{p[0]}", "hold": p[1], "note": p[2]})
    return segs


VOICE = {
    "00": V("00", [("pre", 1.4, "the display settles; no voice, no music for the first seconds"), 1, 2, 3, ("beat1", 0.8, "(beat)"), 4, 5, 6, 7,
                  ("beat2", 0.5, "added: a held breath before the second Yes (the direction puts the two YESes 4 s apart)"), 8, 9,
                  ("sil1", 1.0, "(silence, 1 s)"), 10, 11, 12, ("sil2", 1.5, "(score cut dead; silence, 1.5 s)"), 13, 14,
                  ("sil3", 1.0, "1 s of near silence after \"answer\" (direction, 1:21)"),
                  ("montage", 149 / 24, "no voice: the flash-forward montage (gfx/montage.py, 149 frames), the score building to its peak"),
                  ("title", 5.0, "the title lands on the peak; the score decays into silence")]),
    "01": V("01", [("pre", 0.8, "chapter title"), 1, 2, 3, 4, 5, 6, 7, ("beat1", 0.8, "(beat)"), 8, 9, 10, 11, 12, 13, 14, ("sil1", 1.5, "(silence, 1.5 s)")]),
    "02": V("02", [("pre", 1.0, "chapter title; engine hum"), 1, 2, 3, 4, 5, 6, 7, ("sil1", 1.0, "(silence, 1 s)")]),
    "03": V("03", [("pre", 0.8, "chapter title"), 1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
                  ("sil1", 1.0, "added: the belt runs on for a second before chapter 4 (chapters end on a short silence)")]),
    "04": V("04", [("pre", 1.0, "chapter title; the tannoy, muffled"), 1, 2, 3, 4, ("beat1", 0.4, "added: a held breath before the second Yes, as in the cold open"), 5, 6, 7,
                  ("sil1", 1.0, "(hard stop, silence 1 s)"), 8, 9, ("beat2", 0.8, "(beat)"), 10, 11, 12, ("sil2", 1.5, "(silence, 1.5 s)")]),
    "05": V("05", [("pre", 0.8, "chapter title"), 1, 2, 3, 4, 5, 6, 7, ("sil1", 1.5, "(silence, 1.5 s)")]),
    "06": V("06", [("pre", 2.6, "chapter title over the locked courtroom, room tone, before \"2017.\""), 1, ("beat1", 0.5, "added: the year lands before the sentence"), 2, 3, 4, 5, 6, 7, 8,
                  ("sil1", 2.0, "(silence, 2 s)")]),
    "07": V("07", [("pre", 0.8, "chapter title; rain on concrete"), 1, 2, 3, 4, 5, 6, 7, ("sil1", 1.5, "(silence, 1.5 s)")]),
    "08": V("08", [("pre", 0.8, "chapter title; a clock"), 1, 2, 3, 4, 5, ("sil1", 2.0, "(silence, 2 s: no score, no room tone)"), 6,
                  ("sil2", 3.0, "(silence, 3 s; only room tone returns)")]),
    "09": V("09", [("pre", 0.8, "chapter title; rain"), 1, 2, 3, 4, 5, 6, ("beat1", 0.8, "(beat)"), 7, 8, 9, 10, ("sil1", 2.0, "(silence, 2 s)"), 11, 12, 13, 14, 15, 16,
                  ("sil2", 2.0, "two seconds of silence at the very end")]),
}

# ------------------------------------------------------------------------------------------------ the shots
# Plate shots: {"plate": "stage/camera", "move": in|out|lock, "z": base framing, "c": [cx, cy] as plate fractions}.
# Piece shots: {"piece": name, "in": seconds into the piece}. "type": story type over a plate (gfx/type.html modes).
S = {}
S["00"] = [
    dict(id="00-01", at="00.pre", piece="scale", row="0:00 checkin_hall `scale`: the display settles; OVERWEIGHT", sound="Belt motor, a soft beep. No music for 2 s."),
    dict(id="00-02", at="00.02@0.16", plate="checkin_hall/shoulder", move="in", row="0:04 checkin_hall `shoulder`: her hand slides the booklet across", sound="Paper on laminate"),
    dict(id="00-03", at="00.03", plate="checkin_hall/wide", move="in", type=[dict(mode="place_2014", t0=0.1)], row="0:09 checkin_hall `wide` | 2014 / CHINA", sound="Terminal room tone; a far tannoy"),
    dict(id="00-04", at="00.03@0.45", plate="checkin_hall/profile", move="in", sound="Terminal room tone",
         change="Added (cold open pace, median 1.6-2.4 s): the 10 s line about Dawn checking two bags gets `profile` after the wide instead of holding the wide."),
    dict(id="00-05", at="00.03@0.76", plate="departure_gate/seated", move="in", sound="Terminal room tone; the tannoy",
         change="Added: \"for the next flight of a trip she won\" and the beat over Dawn waiting at the gate with her case, before `seated_called`."),
    dict(id="00-06", at="00.04", plate="departure_gate/seated_called", move="in", row="0:15 departure_gate `seated_called`: her head lifts", sound="The tannoy, closer; the pulse starts",
         note="A still plate: the head lift cannot be seen; the cut from `seated` to the wider `seated_called` carries the call."),
    dict(id="00-07", at="00.04@0.45", plate="inspection_room/enter", move="in", row="0:20 inspection_room `enter`", sound="Door, steel"),
    dict(id="00-08", at="00.04@0.76", plate="inspection_room/wide_pre", move="in", row="0:20 then `wide` (pre-discovery layout)", sound="Door, steel"),
    dict(id="00-09", at="00.05", plate="inspection_room/two_shot_pre", move="in", row="0:27 inspection_room `two_shot` (pre-discovery)", sound="Pulse"),
    dict(id="00-10", at="00.05@0.62", plate="inspection_room/tag", move="in", sound="Pulse",
         change="Added: \"Are these bags hers?\" on the luggage tag (her name on the bag), so `dawn_close` can carry \"she says yes\"."),
    dict(id="00-11", at="00.06", plate="inspection_room/dawn_close", move="in", row="0:27 then `dawn_close` (pre-discovery)", sound="Pulse"),
    dict(id="00-12", at="00.06$-0.2", piece="yes", max=2.95, row="0:33 inspection_room `match`: the two bags, frontal | YES lands on the word", sound="Pulse stops dead on \"Yes.\""),
    dict(id="00-13", at="00.08-0.05", piece="yes", **{"in": 3.0}, max=4.0, row="0:37 the same frame | YES again, a second time, harder", sound=""),
    dict(id="00-14", at="00.09@0.38", plate="hotel_room/pack", move="in", sound="",
         change="Added: \"She packed them herself\" over `pack` (a flash of chapter 3), \"She just paid to carry them\" over the belt."),
    dict(id="00-15", at="00.09@0.70", plate="baggage_belt/belt", move="in", sound="Belt rollers, cut off for the silence"),
    dict(id="00-16", at="00.sil1", plate="inspection_room/handbags", move="in", row="0:43 inspection_room `handbags`", sound="Silence"),
    dict(id="00-17", at="00.10@0.33", piece="flash", max=1.0, row="0:47 evidence_table `purses` | the red trace runs along one seam, 1 s, and is gone", sound="A dry, close zip"),
    dict(id="00-18", at="00.10@0.33+1.0", plate="evidence_table/seam", move="in", row="0:47 push in on the tote", sound="A dry, close zip",
         change="The push in on the tote continues on evidence_table `seam` (the close of the same tote) after the 1 s red flash, so the flash leaves with a cut."),
    dict(id="00-19", at="00.11", plate="void_stage/dawn", move="in", row="0:56 void_stage `dawn` (uniform)", sound="Low drone"),
    dict(id="00-20", at="00.11@0.33", plate="hotel_room/overhead_pre", move="in", sound="Low drone",
         change="Added: \"She believed the handbags were a prize\" on the three gifts laid on her hotel bed (a flash of chapter 3). The Hong Kong shop window is not used for the gifts: its display bags are now other colours on purpose."),
    dict(id="00-21", at="00.11@0.62", plate="aircraft_cabin/window", move="in", sound="Low drone",
         change="Added: \"the trip of her life\" on Dawn at the aircraft window."),
    dict(id="00-22", at="00.12", plate="inspection_room/match", zoom=[1.0, 1.018], row="1:04 inspection_room `match` → void_stage `bags`", sound="The score, about to cut"),
    dict(id="00-23", at="00.12@0.40", plate="void_stage/bags", **{"continue": "00-22"}, row="1:04 match cut on the two bags (registered to the pixel), the room vanishing on \"The luggage was hers.\"", sound="Score cut dead at \"were not.\""),
    dict(id="00-24", at="00.13", plate="courtroom/wide", move="lock", sound="Room tone",
         change="Added: \"Three years later, a court\" on the locked courtroom, so the cut to the sentence lands on \"sentences her to death\"."),
    dict(id="00-25", at="00.13@0.28", plate="void_stage/dawn_high", move="in", type=[dict(mode="death_2017", t0=0.0)], row="1:10 void_stage `dawn_high` | DEATH SENTENCE / 2017", sound="One low impact"),
    dict(id="00-26", at="00.14", plate="prison_exterior/tower", move="in", row="1:17 prison_exterior `tower`", sound="Rain, wind"),
    dict(id="00-27", at="00.14@0.30", plate="hearing_room/wide", move="in", row="1:21 hearing_room `wide`, slow push", sound="A room of people, very quiet"),
    dict(id="00-28", at="00.14@0.62", plate="hearing_room/witness", move="in", row="1:21 slow push to `witness`", sound="1 s of near silence after \"answer\""),
    dict(id="00-29", at="00.montage", piece="montage", row="1:27 the montage, 0.5-0.8 s a shot", sound="The score builds to the film's first peak"),
    dict(id="00-30", at="00.title", piece="title", row="1:37 void_stage `bags` in the beam | THE PRIZE THAT BECAME A PRISON", sound="The score decays to silence over 4 s; cut on the silence to chapter 1"),
]
S["01"] = [
    dict(id="01-01", at="01.pre", plate="chicago_night/wide", move="in", pct=0.03,
         type=[dict(mode="chapter", hash="n=01&title=The+winner", t0=0.0), dict(mode="place", hash="a=CHICAGO", at="01.01@0.55")],
         row="chicago_night `wide` | CHICAGO on the wide", sound="City through glass; the score warms (spare piano)"),
    dict(id="01-02", at="01.02@0.35", plate="chicago_night/window", move="in", row="→ `profile` (*new*): Dawn at the glass", sound="City through glass",
         sub="chicago_night `profile` (new) has no plate: `window` (Dawn at the glass from behind) stands in; no mug."),
    dict(id="01-03", at="01.02@0.80", plate="chicago_night/suitcase", move="in", sound="City through glass",
         change="Added: \"and loved to travel\" on her packed case by the door (the apartment's own plate)."),
    dict(id="01-04", at="01.03@0.27", plate="evidence_table/overhead", move="in", row="evidence_table `motifs` (*new*)", sound="Pencils, paper",
         sub="evidence_table `motifs` (new) has no plate: `overhead` (papers and photographs under the lamp) stands in."),
    dict(id="01-05", at="01.03@0.62", plate="evidence_table/push", move="in", row="evidence_table `entries` (*new*)", sound="Pencils, paper",
         sub="evidence_table `entries` (new) has no plate: `push` (the lamp over loose papers) stands in."),
    dict(id="01-06", at="01.04", plate="home/dining", move="in", row="home `dining` warm, Gene seated at the head of the table, Tim beside", sound="Low room, a clock",
         sub="home `dining` exists only empty and in the cold blind light: Gene and Tim are not in it (decision 1's seated Gene is not built). It weakens the full-then-empty chair the film plants for chapter 8."),
    dict(id="01-07", at="01.04@0.44", piece="doc_gene", gen=dict(marks=[dict(phrase="He’s an Army veteran, and a retired Chicago Police Sergeant of 32 years.", at="01.04@0.50", dur=0.7)]),
         sound="Paper", change="Added: Gene's service lit on Tim's 2024 statement (S1 p. 2) as the voice gives it (design/edit/shots/s1_gene.json), since no plate shows Gene."),
    dict(id="01-07b", at="01.04@0.80", plate="tim_desk/window", move="in", sound="Low room, a clock",
         change="Added: \"Tim had been a Chicago police officer himself. A family that knew what danger looked like.\" on Tim's lamp-lit room (chapter 7's set)."),
    dict(id="01-08", at="01.06", plate="home/kitchen", move="in", row="home `kitchen`", sound="One muted chime"),
    dict(id="01-09", at="01.07", plate="evidence_table/laptop", move="in", row="→ `kitchen_over` (*new*): the laptop screen", sound="",
         sub="home `kitchen_over` (new) has no plate: evidence_table `laptop` (the laptop glowing on a dark table) stands in."),
    dict(id="01-10", at="01.08", piece="email", max=7.5, row="evidence_table `screen`: the email | the prize wording (three versions)", sound=""),
    dict(id="01-11", at="01.08@0.51", plate="departure_gate/wide", move="in", sound="A far tannoy",
         change="Added: \"people ready to fly her across the world\" on the departure gate (the 7.5 s email cannot hold the whole 14 s line)."),
    dict(id="01-12", at="01.09", piece="search", max=5.5, row="evidence_table `screen`: a search | greeked results", sound="Keys"),
    dict(id="01-13", at="01.09@0.52", plate="evidence_table/passport", move="in", sound="Paper", change="Added: \"she sent her passport details\" on the passport."),
    dict(id="01-14", at="01.10", plate="chicago_night/wide", move="out", sound="City through glass",
         change="\"Then the thing that ended her doubts arrived\" back in her apartment (the wide, no type, a pull back)."),
    dict(id="01-15", at="01.11", plate="departure_gate/window", move="in", row="departure_gate `window`", sound="A boarding chime",
         sub="evidence_table `tickets` (new) has no plate: \"The tickets. Real tickets to Hong Kong\" goes on the aircraft at the gate (`window`), the row the script puts last."),
    dict(id="01-16", at="01.13", plate="aircraft_cabin/aisle", move="in", sound="Engine hum, low", change="Added: \"The first part of the promise was true\" in the aircraft cabin."),
    dict(id="01-17", at="01.14", plate="hongkong_street/window", move="in", sound="The score thins; silence 1.5 s",
         change="Added: the chapter ends on a flash-forward to the trip (a Hong Kong shop window of handbags, not the gifts) under \"the deception was hidden in everything that came after\"."),
]
S["02"] = [
    dict(id="02-01", at="02.pre", plate="aircraft_cabin/window", move="in", type=[dict(mode="chapter", hash="n=02&title=Eighteen+days", t0=0.0)],
         row="aircraft_cabin `window`", sound="Engine hum"),
    dict(id="02-02", at="02.01@0.40", piece="route_leg1", **{"in": 2.2}, row="aircraft_cabin `over` | the route draws Chicago → Hong Kong; 9 DAYS", sound="Engine hum",
         change="The route map comes in on \"nine days in Hong Kong\" from 2.2 s into leg1, so HONG KONG / 9 DAYS land just after the voice; aircraft_cabin `over` is not used here (it plays in chapter 3)."),
    dict(id="02-03", at="02.01@0.70", plate="hongkong_street/wide", move="in", row="hongkong_street `wide` | HONG KONG on the wide; 9 DAYS", sound="Street, trams, rain on awnings",
         change="No HONG KONG / 9 DAYS super on the street wide: the route map has just put both on screen 2 s earlier."),
    dict(id="02-05", at="02.02", piece="route_mainland", max=4.4, row="train | ABOUT 9 MORE DAYS; the route extends into the mainland", sound="Rails, far"),
    dict(id="02-06", at="02.02@0.48", plate="train/aisle", move="in", row="train `seat`, `aisle`", sound="Rails"),
    dict(id="02-07", at="02.03", plate="train/seat", move="in", row="train `seat`", sound="Rails"),
    dict(id="02-08", at="02.04", piece="email", **{"in": 4.0}, max=3.5, sound="",
         change="Added: \"The email became a ticket. The ticket became a city. And the city became a relationship\" cut on each noun: the email, the passport (the ticket stand-in), the city from the hotel, the two men with her."),
    dict(id="02-09", at="02.04@0.15", plate="evidence_table/passport", move="in", z=1.03, sound="Paper"),
    dict(id="02-10", at="02.04@0.33", plate="hotel_room/window", move="in", row="hotel_room `window`", sound="Air conditioner, the city far below"),
    dict(id="02-11", at="02.04@0.52", plate="hongkong_street/company", move="in", row="hongkong_street `company` (*new*): Dawn walking with two men, from behind", sound="Street"),
    dict(id="02-12", at="02.05", piece="route_mainland", **{"in": 4.5}, row="route map: the dashed line toward Australia", sound="The travel pad"),
    dict(id="02-13", at="02.06", plate="train/rack", move="in", sound="Rails", change="Added: \"the trip of her life was still going\" on her case on the train's rack."),
    dict(id="02-14", at="02.07", plate="evidence_table/purses", move="in", c=[0.72, 0.45], z=1.04, sound="The travel pad drops out on \"one more gift\"",
         change="The chapter ends on the gift itself, the cognac tote on the evidence table (\"one more gift for her\"), a flash-forward, instead of the route map."),
]
S["03"] = [
    dict(id="03-01", at="03.pre", plate="hotel_room/accept", move="in", type=[dict(mode="chapter", hash="n=03&title=The+gift", t0=0.0)],
         row="hotel_room `accept` (*new*): Dawn on the bed, the tote in her hands", sound="A soft room"),
    dict(id="03-02", at="03.01@0.86", plate="hotel_room/overhead_pre", move="in", sound="A soft room", change="Added: \"Designer handbags. She accepted them.\" over the gifts on the bed from above."),
    dict(id="03-03", at="03.02@0.20", plate="aircraft_cabin/over", move="in", sound="Engine hum, far", change="Added: \"the people who had paid for weeks of her life\" on the paid-for flight."),
    dict(id="03-04", at="03.03", plate="hotel_room/overhead", move="in", sound="Zips", change="Added: \"Her luggage was already full\" on the packed case from above."),
    dict(id="03-05", at="03.04", plate="leather_market/wide", move="in", row="leather_market `wide`", sound="Market, metal shutters"),
    dict(id="03-06", at="03.04@0.45", plate="leather_market/stall", move="in", row="leather_market `stall`", sound="Market"),
    dict(id="03-07", at="03.04@0.72", plate="leather_market/purchase", move="in", row="leather_market `purchase`", sound="Market"),
    dict(id="03-08", at="03.05", plate="hotel_room/pack", move="in", row="hotel_room `pack`", sound="Zips"),
    dict(id="03-09", at="03.05@0.62", plate="baggage_belt/overhead", move="in", sound="Belt rollers", change="Added: \"Both checked in her name\" on the two bags on the belt from above."),
    dict(id="03-10", at="03.06", plate="checkin_hall/wide", move="in", sound="Terminal room tone", change="Added: \"And at the check-in desk\" on the check-in wide (no type), so the scale lands with \"Overweight\"."),
    dict(id="03-11", at="03.07-1.3", piece="scale", row="checkin_hall `scale` (the cold open's first shot, matched) | OVERWEIGHT", sound="The same beep as 0:00"),
    dict(id="03-12", at="03.08", plate="checkin_hall/shoulder", move="in", sound="Paper on laminate", change="Added: \"She paid the fee\" on the cold open's own shot of her hand paying (the plant paid on screen)."),
    dict(id="03-13", at="03.09", piece="doc_fee", gen=dict(marks=[dict(phrase="she even paid a small excess weight fee since the luggage was slightly over the weight limit", at="03.09@0.12", dur=0.8)]),
         sound="Paper", change="Added: \"Tim put that detail in his testimony\" over the testimony itself, the fee line lit (S1 p. 1, design/edit/shots/s1_fee.json)."),
    dict(id="03-14", at="03.10", piece="trace", row="evidence_table `purses`: the seam | the red line traces the seam in full", sound="A small metallic click as it closes"),
    dict(id="03-15", at="03.10@0.42", piece="cutaway", max=4.6, row="then the cut-away closes (seam graphic)", sound="A small metallic click as it closes"),
    dict(id="03-16", at="03.10@0.80", plate="baggage_belt/curtain", move="in", row="baggage_belt `curtain`, `belt`", sound="Belt rollers; the pulse returns",
         change="The seam and cut-away move to the last line (\"whatever was hidden in those linings\") so they land on the words; `belt` already played in the cold open, so `curtain` ends the chapter."),
]
S["04"] = [
    dict(id="04-01", at="04.pre", plate="departure_gate/seated_called", move="in", pct=0.04, type=[dict(mode="chapter", hash="n=04&title=Yes", t0=0.0)],
         row="departure_gate `seated_called` (the cold open's shot, now held longer)", sound="The tannoy, muffled"),
    dict(id="04-02", at="04.01@0.45", plate="inspection_room/enter", move="in", row="inspection_room `enter`", sound="Door"),
    dict(id="04-03", at="04.01@0.75", plate="inspection_room/wide_pre", move="in", row="inspection_room `wide`", sound="Door"),
    dict(id="04-04", at="04.02", piece="doc_yes", sound="Paper",
         change="Added: \"The officers ask whether they are hers\" on Tim's statement (S1 p. 1, gfx/shots/s1_yes.json), the line \"to which she responded 'yes'\" lighting just before the YES."),
    dict(id="04-05", at="04.03-0.05", piece="yes", max=2.95, row="inspection_room `match` | YES, YES (the cold open's type, same place)", sound=""),
    dict(id="04-06", at="04.05-0.05", piece="yes", **{"in": 3.0}, max=4.0, row="(the second YES)", sound=""),
    dict(id="04-07", at="04.06@0.55", plate="inspection_room/dawn_close", move="in", sound="", change="Added: \"They are her bags.\" on Dawn."),
    dict(id="04-08", at="04.07", plate="inspection_room/handbags_touch", move="in", row="inspection_room `handbags`, the officer's hand on the tote", sound="Hard stop",
         note="`handbags_touch` (published during this edit) is the officer's hand lifting the tote."),
    dict(id="04-09", at="04.08", plate="inspection_room/two_shot", move="in", sound="Silence, then room tone", change="Added: \"the two conversations happening in that room\" on the two-shot."),
    dict(id="04-10", at="04.08@0.40", piece="split", gen=dict(cut_at="04.08@0.68"), row="Split frame: evidence_table `purses` left, inspection_room `handbags` right, the cut-away reopening on the right", sound="Silence, then room tone",
         note="Re-rendered at the shot's length with the right half's cut on \"The officers are investigating\"."),
    dict(id="04-11", at="04.09", plate="inspection_room/empty_ch05", move="in", row="inspection_room `empty` (Ch 05 layout)", sound="Room tone"),
    dict(id="04-12", at="04.09@0.25", plate="inspection_room/match", move="in", pct=0.02, type=[dict(mode="yes", at="04.09@0.50")], sound="",
         change="\"The same room. The same bags. The same word. Two different meanings.\" cut on each phrase: the room, the bags (YES landing on \"The same word\"), then the split frame again."),
    dict(id="04-13", at="04.09@0.75", piece="split_r7", **{"in": 3.2}, max=2.38, sound=""),
    dict(id="04-14", at="04.10", plate="inspection_room/tag", move="in", sound="Room tone", change="Added: \"One detail doesn't fit neatly\" on the luggage tag (where a destination would be)."),
    dict(id="04-15", at="04.10@0.12", plate="departure_gate/window", move="in", c=[0.4, 0.5], z=1.03, sound="A far jet", change="Added: \"flying on to Australia\" on the aircraft at the gate."),
    dict(id="04-16", at="04.10@0.33", plate="evidence_table/page", move="in", sound="Paper",
         change="Added: \"a journalist saw a court account\" on a blank sheet: the account is not shown because we have not seen it."),
    dict(id="04-17", at="04.10@0.58", piece="route_split", row="route map: two dashed lines from the mainland, one to Australia and one to Qingdao, neither resolved", sound="",
         change="The map comes in on \"a different flight ... to Qingdao\" so the two lines draw as the voice names them."),
    dict(id="04-18", at="04.11", plate="inspection_room/overhead", move="in", sound="", change="Added: \"drugs were found in luggage she had checked\" on the opened bags from above."),
    dict(id="04-19", at="04.11@0.62", plate="detention_corridor/corridor", move="in", type=[dict(mode="place", hash="a=2014", at="04.11@0.68")], row="detention_corridor `corridor` | 2014", sound="A door closes far down the corridor"),
    dict(id="04-20", at="04.12", plate="inspection_room/empty", move="lock", sound="Room tone, then silence",
         change="\"The trip ended in that room\" back in the empty inspection room, to end the chapter."),
]
S["05"] = [
    dict(id="05-01", at="05.pre", plate="detention_corridor/door", move="in", type=[dict(mode="chapter", hash="n=05&title=Three+years", t0=0.0)], row="detention_corridor `door`", sound="Fluorescent hum"),
    dict(id="05-02", at="05.01@0.39", plate="detention_corridor/chair", move="in", row="detention_corridor `chair`", sound="Fluorescent hum"),
    dict(id="05-03", at="05.02", piece="doc_emails", gen=dict(marks=[dict(phrase="answered all their questions, produced the emails she received from the organizers", at="05.02@0.24", dur=1.2)]),
         sound="Paper", change="Added: \"she answered investigators' questions, and gave them the emails\" lit on Tim's statement (S1 p. 2, design/edit/shots/s1_emails.json): the emails planted in chapter 1, paid on screen."),
    dict(id="05-04", at="05.02@0.72", piece="email", **{"in": 1.5}, max=6.0, sound="", change="Added: \"The same emails that had started it all\" on the prize email again."),
    dict(id="05-05", at="05.03", plate="detention_corridor/envelope", move="in", row="detention_corridor `envelope_high`", sound="Paper",
         sub="detention_corridor `envelope_high` has no plate: `envelope` stands in."),
    dict(id="05-06", at="05.04", plate="detention_corridor/door", z=1.25, c=[0.5, 0.42], move="in", sound="Fluorescent hum",
         sub="A closer framing of `door` (1.25x of the plate) for \"something worse\"; no new picture."),
    dict(id="05-07", at="05.04@0.15", plate="hearing_room/hands", move="in", sound="A large quiet room",
         change="The allegation is carried by Tim's hands on his testimony and the empty dais, never by the detention facility: nothing of the event is shown."),
    dict(id="05-08", at="05.04@0.62", plate="hearing_room/dais", move="in", sound="A large quiet room"),
    dict(id="05-09a", at="05.05", plate="evidence_table/page", move="in", c=[0.5, 0.45], sound="A clock, very low",
         change="Added: \"We are not going to recreate it. It is serious enough to state plainly\" on a blank sheet (the film's sign for what it will not show)."),
    dict(id="05-09", at="05.05@0.45", plate="void_stage/dawn", move="out", sound="A clock, very low", change="Added: \"Dawn has already lost control of so much of her own story\" on Dawn alone in the light, a slow pull back."),
    dict(id="05-10", at="05.06", piece="calendar", max=7.5, row="void_stage `pool`: the empty circle of light, slow push | the calendar rolls 2014 → 2017", sound="A clock, very low",
         sub="void_stage `pool` (the empty circle) has no plate: the calendar (gfx/type.html `calendar`) runs beside void_stage `bags` in the beam."),
    dict(id="05-11", at="05.07", plate="detention_corridor/corridor", move="lock", row="detention_corridor `corridor`, locked, long", sound="The clock stops on \"worse\""),
]
S["06"] = [
    dict(id="06-01", at="06.pre", plate="courtroom/wide", move="lock", type=[dict(mode="chapter", hash="n=06&title=The+sentence", t0=0.0)], row="courtroom `wide`, locked | 2017", sound="Room tone, no gavel",
         change="No 2017 super on the courtroom: the voice says \"2017.\" and the sentence card brings 2017 on the next shot, a second later."),
    dict(id="06-02", at="06.02", plate="void_stage/dawn_close", move="in", pct=0.03, type=[dict(mode="death_2017", t0=0.0)], row="void_stage `dawn_close` (*new*), uniform, head bowed | DEATH SENTENCE WITH TWO-YEAR REPRIEVE", sound="One low impact at \"death sentence\""),
    dict(id="06-03", at="06.03@0.10", plate="courtroom/dock", move="in", row="courtroom `dock`: her hands on the rail", sound="Room tone"),
    dict(id="06-04", at="06.03@0.44", plate="void_stage/dawn_high", move="in", sound="Room tone", change="Added: \"a suspended death sentence\" on the high view of her in the light."),
    dict(id="06-05", at="06.03@0.63", plate="void_stage/dawn_close", move="in", pct=0.03, type=[dict(mode="sentence_life", sync=dict(t=3.45, at="06.03@0.84", min_tin=1.4))],
         row="… which changes in place to LIFE IN PRISON", sound="Nothing at \"life\"", note="The card is already up when the shot opens; the change to LIFE IN PRISON lands on \"life in prison\"."),
    dict(id="06-06", at="06.04", plate="prison_exterior/wall", move="in", sound="Rain on concrete", change="Added: \"China sees the case as closed\" on the prison wall."),
    dict(id="06-07", at="06.04@0.17", plate="evidence_table/pair", move="in", row="evidence_table `pair`: the ministry's words on the left sheet, word for word from Reuters | otherwise the sheet stays blank", sound="Paper",
         note="Blank: no verbatim Reuters quote is in the archive, so the sheets stay blank (the script's rule)."),
    dict(id="06-08", at="06.04@0.66", plate="prison_exterior/tower", move="in", sound="Rain, wind", change="Added: \"their legal rights and health were being protected\" on the prison tower."),
    dict(id="06-09", at="06.05", plate="hongkong_street/company", move="in", sound="Street, far", change="Added: \"Her family sees a scam victim\" on the organisers walking with her."),
    dict(id="06-10", at="06.05@0.52", plate="baggage_belt/belt", move="in", z=1.03, sound="Belt rollers", change="Added: \"someone who carries drugs for traffickers without knowing it\" on the bags on the belt."),
    dict(id="06-11", at="06.06", plate="courtroom/bench", move="in", row="courtroom `bench`", sound="Room tone"),
    dict(id="06-12", at="06.06@0.52", plate="void_stage/bags", move="in", row="void_stage `divide` (*new*): the bags in one pool", sound="The score thins to one held note",
         sub="void_stage `divide` (new) has no plate: a cut from the bags in their pool to Dawn in hers stands in for the two pools in one frame."),
    dict(id="06-13", at="06.06@0.78", plate="void_stage/dawn", move="in", row="… Dawn in the other", sound="The score thins to one held note"),
    dict(id="06-14", at="06.07", plate="void_stage/dawn_close", move="lock", row="void_stage `dawn_close`, locked, on \"Deceived. And guilty anyway.\"", sound="Silence, 2 s, then cut"),
]
S["07"] = [
    dict(id="07-01", at="07.pre", plate="prison_exterior/gate", move="in", type=[dict(mode="chapter", hash="n=07&title=The+wait", t0=0.0)], row="prison_exterior `wall`, `gate`", sound="Rain on concrete",
         change="The gate opens the chapter and the wall follows (the wall played 80 s earlier in chapter 6)."),
    dict(id="07-02", at="07.01@0.50", plate="prison_exterior/wall", move="in", row="prison_exterior `wall`", sound="Rain on concrete"),
    dict(id="07-03", at="07.02", plate="visiting_room/wide", move="in", row="visiting_room `wide`", sound="The phone line's hiss"),
    dict(id="07-04", at="07.02@0.23", plate="visiting_room/glass", move="in", row="visiting_room `glass` (uniform)", sound="The phone line's hiss",
         note="The plate still shows Dawn in the short-sleeved top, not the long-sleeved uniform DECISIONS sets for prison scenes."),
    dict(id="07-05", at="07.02@0.555", piece="counter", max=14.0, row="void_stage `cell_far` → `cell_floor` (*new*), the pull back | 2014 – 2026, the year counter rolling", sound="A low pulse, very slow",
         sub="void_stage `cell_floor` (new) has no plate: the counter (`counter`) pulls back on `cell_far` alone."),
    dict(id="07-06", at="07.03", plate="tim_desk/window", move="in", row="tim_desk: letters, the lamp", sound="Pen on paper"),
    dict(id="07-07", at="07.03@0.30", plate="tim_desk/letters", move="in", row="tim_desk: letters", sound="Pen on paper"),
    dict(id="07-08", at="07.03@0.47", plate="hearing_room/wide", move="in", type=[dict(mode="place", hash="a=2024&pre=SEPTEMBER", at="07.03@0.49")], row="hearing_room `wide` | SEPTEMBER 2024", sound="A large quiet room"),
    dict(id="07-09", at="07.03@0.76", plate="hearing_room/witness", move="in", row="hearing_room `witness`", sound="A large quiet room"),
    dict(id="07-10", at="07.04", plate="tim_desk/desk", move="in", type=[dict(mode="place", hash="a=2025&pre=MAY", t0=0.15)], row="tim_desk: the bill page (when it is in the archive) | MAY 2025", sound="",
         sub="The bill page is not in the archive: `desk` (Tim writing) carries MAY 2025."),
    dict(id="07-11", at="07.04@0.45", plate="hearing_room/dais", move="in", sound="A large quiet room", change="Added: \"Members of Congress introduced a bipartisan bill\" on the hearing room's dais, then \"another American imprisoned in China\" on the prison tower."),
    dict(id="07-11b", at="07.04@0.74", plate="prison_exterior/tower", move="in", sound="Rain, wind"),
    dict(id="07-12", at="07.05", plate="tim_desk/letters", z=1.3, c=[0.45, 0.6], move="in", sound="Paper",
         change="\"Every letter, every hearing, every request\" on a closer framing of the letters (1.3x), then \"a door that might open\" on the detention door."),
    dict(id="07-13", at="07.05@0.55", plate="detention_corridor/door", move="in", sound="Fluorescent hum"),
    dict(id="07-14", at="07.06", plate="void_stage/cell_close", move="out", sound="A low pulse", change="Added: \"None of them brought her home\" on the cell."),
    dict(id="07-15", at="07.07", piece="father", max=7.0, row="evidence_table `page`: S1 with \"not going to live long enough to see his daughter free\" lit | the marker wipe", sound="Paper"),
]
S["08"] = [
    dict(id="08-01", at="08.pre", plate="home/dining", move="in", pct=0.05, type=[dict(mode="chapter", hash="n=08&title=The+father", t0=0.0)],
         row="home `dining`, cold blind light, Gene alone at the head of the table", sound="A clock",
         sub="home `dining` has no Gene: the room is empty (decision 1's seated Gene is not built)."),
    dict(id="08-02", at="08.01@0.60", plate="home/dining", z=1.35, c=[0.14, 0.2], move="in", row="home `blinds` (*new*)", sound="A clock",
         sub="home `blinds` (new) has no plate: a 1.35x framing of the blinds in `dining` stands in (upscaled, soft)."),
    dict(id="08-03", at="08.02", plate="void_stage/dawn_high", move="out", sound="A clock", change="Added: \"one person he could not bring home\" on Dawn small in the light (home `chair` with Gene in profile is not built)."),
    dict(id="08-04", at="08.03", plate="hearing_room/witness", move="in", sound="A large quiet room, far", change="Added: \"By 2024, his family said\" on Tim at the witness table (he told Congress)."),
    dict(id="08-05", at="08.03@0.55", plate="chicago_night/suitcase", move="in", sound="A clock", change="Added: \"help her rebuild her life after prison\" on the warm hall of chapter 1, her case by the door."),
    dict(id="08-06", at="08.04", plate="void_stage/cell_far", move="out", sound="A clock", change="Added: \"a daughter who had already lost ten years\" on the far cell."),
    dict(id="08-07", at="08.05", piece="gene", row="home `chair` | JANUARY 25, 2026", sound="A clock, then nothing",
         sub="Gene in profile in the chair is not built: the date sits over the empty chair (`date_gene`), so the straight cut from full to empty cannot happen yet."),
    dict(id="08-08", at="08.sil1", plate="home/chair", z=1.18, c=[0.62, 0.5], move="lock", row="home `chair`, the same frame, empty (straight cut) → void_stage `chair` (*new*)", sound="Total silence; then room tone returns",
         sub="The cut on the silence goes to a closer framing of the same empty chair (1.18x), the date leaving with the cut; void_stage `chair` (new) has no plate, so the chair holds through the 3 s silence."),
]
S["09"] = [
    dict(id="09-01", at="09.pre", plate="prison_exterior/gate", move="in", c=[0.5, 0.55], type=[dict(mode="chapter", hash="n=09&title=When%3F", t0=0.0), dict(mode="place", hash="a=2026&pre=JULY", at="09.01@0.25")],
         row="prison_exterior `gate` | JULY 2026", sound="Rain"),
    dict(id="09-02", at="09.02", plate="hearing_room/hands", move="in", sound="A large quiet room",
         change="Added: \"He told lawmakers\" on Tim's hands on his statement; her description then plays over the visiting room seen from afar, never on her face."),
    dict(id="09-03", at="09.02@0.28", plate="visiting_room/wide", move="in", row="visiting_room `reverse` (*new*): over Dawn's shoulder through the glass to Tim", sound="The line's hiss; nothing else",
         sub="visiting_room `reverse` (new) has no plate: `wide` (the booth from across the room) stands in."),
    dict(id="09-04", at="09.03", plate="visiting_room/glass", move="lock", row="visiting_room `glass`, locked, long hold", sound="Silence under \"When would she be released?\""),
    dict(id="09-05", at="09.06", plate="visiting_room/empty", move="in", row="visiting_room `empty`", sound=""),
    dict(id="09-06", at="09.07", plate="hearing_room/witness", move="in", type=[dict(mode="place", hash="a=2026&pre=SEPTEMBER", t0=0.1)], row="hearing_room `witness` | SEPTEMBER 2026", sound="A large quiet room"),
    dict(id="09-07", at="09.07@0.50", plate="home/chair", move="in", row="home `chair`, empty", sound=""),
    dict(id="09-08", at="09.07@0.78", plate="tim_desk/desk", move="in", sound="Pen on paper", change="Added: \"a brother still fighting\" on Tim at his desk."),
    dict(id="09-09", at="09.08", plate="hearing_room/wide", move="in", row="hearing_room `wide` (the cold open's last shot, matched)", sound=""),
    dict(id="09-10", at="09.09", plate="void_stage/dawn", move="in", row="void_stage `dawn`", sound="Silence"),
    dict(id="09-11", at="09.11", plate="prison_exterior/wall", move="out", sound="Rain", change="Added: the status line on the prison wall."),
    dict(id="09-12", at="09.11@0.55", plate="tim_desk/window", move="in", sound="", change="Added: \"Her family is still asking\" on Tim's lit window."),
    dict(id="09-13", at="09.12", plate="evidence_table/purses", move="in", c=[0.72, 0.45], z=1.04, sound="", change="Added: the State Department's advice over the gifts and the belt, \"weeks in their company\" over the organisers."),
    dict(id="09-14", at="09.12@0.35", plate="baggage_belt/curtain", move="in", sound=""),
    dict(id="09-15", at="09.12@0.64", plate="hongkong_street/company", move="in", sound=""),
    dict(id="09-16", at="09.13", plate="inspection_room/wide_pre", move="in", sound="", change="Added: \"in a room at an airport\" on the inspection room before the bags."),
    dict(id="09-17", at="09.13@0.45", plate="inspection_room/match", zoom=[1.0, 1.035], type=[dict(mode="yes", at="09.13$-0.25")],
         row="inspection_room `match` → void_stage `bags` | YES, in its cold-open place", sound="The opening drone returns quietly"),
    dict(id="09-18", at="09.14", plate="void_stage/bags", **{"continue": "09-17"}, type=[dict(mode="yes_when", t0=0.0)],
         row="match cut on the bags; YES erodes and rises as WHEN?; then void_stage `bags`, held, the end screen", sound="Resolves to one warm piano note; two seconds of silence at the very end",
         note="WHEN? stays up through the end card; the YouTube end-screen elements go clear of the bags and the word."),
]

PIECES = {
    "scale": dict(file="out/gfx/r7/01_scale.mp4", fixed=True, about="the scale display: the bar fills, OVERWEIGHT from 1.25 s",
                  gen=dict(tool="doc", shot="gfx/shots/scale_overweight.json")),
    "yes": dict(file="out/gfx/r7/03_yes.mp4", about="YES lands at 0 s; the second YES on a tighter frame at 3.0 s",
                gen=dict(tool="plate_type", mode="yes", plate="frames/raw/inspection_room/match.png")),
    "flash": dict(file="out/gfx/r7/04_flash.mp4", fixed=True, about="the red seam, 1 s, gone with the cut",
                  gen=dict(tool="seam", mode="flash", bg="frames/graded/evidence_table/purses.jpg")),
    "montage": dict(file="out/gfx/r7/06_montage.mp4", fixed=True, about="the flash-forward, ten shots", gen=dict(tool="montage")),
    "title": dict(file="out/gfx/r7/07_title.mp4", about="THE PRIZE THAT BECAME A PRISON over the bags",
                  gen=dict(tool="plate_type", mode="title", plate="frames/raw/void_stage/bags.png")),
    "email": dict(file="out/gfx/r7/09_email.mp4", fixed=True, about="the prize email; its line cycles the three accounts",
                  gen=dict(tool="doc", shot="gfx/shots/screen_email.json")),
    "search": dict(file="out/gfx/r7/10_search.mp4", fixed=True, about="the search, greeked results", gen=dict(tool="doc", shot="gfx/shots/screen_search.json")),
    "route_leg1": dict(file="out/gfx/r7/11_route_leg1.mp4", about="Chicago → Hong Kong, HONG KONG 3.0 s, 9 DAYS 3.6 s",
                       gen=dict(tool="canvas", page="gfx/route.html", mode="leg1")),
    "route_mainland": dict(file="out/gfx/r7/11_route_mainland.mp4", about="MAINLAND CHINA 1.7 s, ABOUT 9 MORE DAYS 2.2 s; the Australia line 4.6-6.2 s",
                           gen=dict(tool="canvas", page="gfx/route.html", mode="mainland")),
    "route_split": dict(file="out/gfx/r7/11_route_split.mp4", about="Australia and Qingdao, dashed, labels at 2.4 s",
                        gen=dict(tool="canvas", page="gfx/route.html", mode="split")),
    "trace": dict(file="out/gfx/r7/12_trace.mp4", about="the red trace along the tote's seam, drawn over 1.8 s",
                  gen=dict(tool="seam", mode="trace", bg="frames/graded/evidence_table/purses.jpg")),
    "cutaway": dict(file="out/gfx/r7/13_cutaway.mp4", about="the section opens 1.3-2.1 s, closes 3.6-4.05 s", gen=dict(tool="seam", mode="cutaway")),
    "doc_yes": dict(file="out/gfx/r7/14_doc.mp4", about="S1 p. 1, the first 'yes' line lit at 1.0 s", gen=dict(tool="doc", shot="gfx/shots/s1_yes.json")),
    "split": dict(file=None, about="the split frame, the right half cutting to the cut-away", gen=dict(tool="split", cut=2.2)),
    "split_r7": dict(file="out/gfx/r7/15_splitframe.mp4", about="the split frame with the right half cut to the cut-away at 2.2 s, held open", gen=dict(tool="split", cut=2.2)),
    "calendar": dict(file="out/gfx/r7/16_calendar.mp4", about="2014 → 2017 beside the bags, 1.7 s a year",
                     gen=dict(tool="plate_type", mode="calendar", plate="frames/raw/void_stage/bags.png")),
    "counter": dict(file="out/gfx/r7/18_counter.mp4", about="2014 → 2026 over the far cell, the pull back",
                    gen=dict(tool="plate_type", mode="counter", plate="frames/raw/void_stage/cell_far.png", push=[1.6, 0.7])),
    "father": dict(file="out/gfx/r7/19_father.mp4", about="S1 p. 2, \"not going to live long enough to see his daughter free\" lit at 1.2 s",
                   gen=dict(tool="doc", shot="gfx/shots/s1_father.json")),
    "gene": dict(file="out/gfx/r7/20_gene.mp4", about="JANUARY 25, 2026 over the empty chair",
                 gen=dict(tool="plate_type", mode="date_gene", plate="frames/raw/home/chair.png")),
    "doc_fee": dict(file=None, about="S1 p. 1, the excess-weight fee line lit", gen=dict(tool="doc", shot="design/edit/shots/s1_fee.json")),
    "doc_emails": dict(file=None, about="S1 p. 2, the emails line lit", gen=dict(tool="doc", shot="design/edit/shots/s1_emails.json")),
    "doc_gene": dict(file=None, about="S1 p. 2, Gene's and Tim's service lit", gen=dict(tool="doc", shot="design/edit/shots/s1_gene.json")),
}

CHANGES = [
    "Timing: the cut runs on the scratch narration's measured line lengths (`audio/vo/scratch/lines.json`, 101 lines, each matched to its script paragraph by chapter and number), with a 0.35 s breath between lines and the script's written silences and beats as holds (a beat is 0.8 s). The scratch voice speaks at 157-174 words a minute in chapters 0-6 and 128-137 in chapters 7-9, quicker than the script's plan in the first half, so the film runs 12:09 rather than the script's estimated 12:55. Without a lines.json, `time` falls back to word counts at each chapter's `rate` in `cut.json` (which gave 12:54).",
    "Holds added to the voice clock (all logged in `cut.json` as holds with a note): 1.4 s before the first line (the display settles, \"No music for 2 s\"); a 0.5 s breath before the cold open's second \"Yes.\" (the direction puts the two YESes 4 s apart) and 0.4 s in chapter 4; 0.8-1.0 s before each chapter's first line so its title can be read (2.6 s in chapter 6, over the locked courtroom); 0.5 s between \"2017.\" and the sentence; 1 s at the end of chapter 3, where the script has none.",
    "The cold open's montage is gfx/montage.py's 6.2 s flash-forward (ten shots, 0.8 s down to 0.5 s each), then the 5 s title: 11.2 s with no voice, against the script's \"10 s montage ... 5 s\" (ten shots at 0.5-0.8 s cannot fill 10 s).",
    "The chapter titles (gfx/type.html `chapter`) sit on each chapter's first shot and leave before its cut; the cold open has the film title instead.",
    "The flash-forward and the end use the same match cut on the two bags (inspection_room `match` → void_stage `bags`): the push is carried across the cut at the same speed, so the bags stay registered.",
]

PROBLEMS = [
    "Gene is in no plate. Chapter 1's family and all of chapter 8 play on the empty dining room, so the film's planned cut from Gene in his chair to the same chair empty cannot happen; chapter 8 is carried by stand-ins (Tim at the witness table, the Chicago suitcase, the far cell) and is the weakest chapter. Needs: home `dining` with Gene (and Tim) warm for chapter 1, Gene alone in the cold light and in profile in `chair` for chapter 8.",
    "Nothing moves inside the frame: every shot is a still plate with a 2-8 % push. No hand slides the booklet, no head lifts to the tannoy, no one walks; over twelve minutes it reads as a moving slideshow, and the cold open's median shot is 3.0 s against the script's 1.6-2.4 s (the montage's ten cuts aside).",
    "Prison costume continuity: Dawn wears the short-sleeved top at the courtroom dock (06-03, and in the montage) and in the visiting room (07-04, 09-04), while the Void Stage plates have the long-sleeved uniform DECISIONS sets for every prison scene, so the cut alternates between the two outfits.",
    "The tote changes colour between plates: since the 23:13 republish the evidence-table tote is mustard, the inspection-room tote is brown in the split frame (04-10, 04-13) and mustard in `handbags`/`handbags_touch`, and the hotel tote is cognac. The split frame, whose point is \"the same tote\", shows two different bags.",
    "A small pool of plates, mostly 1280x720: 79 plates over 165 shots, with Dawn standing in the void, Tim at the witness table and the inspection bags each three or four times, and the prison exterior seven times. The 1280 plates are upscaled 1.5x (four framings to 1.18-1.35x more) and look soft beside the 2560 plates (the bags, the purses, the inspection lineup).",
    "Smaller: the Void Stage is 12 % of the running time against 20 %; the emails line on Tim's statement (05-03) is small on a phone; the water glass on Tim's witness desk refracts into what reads as a white figurine; chapter 6's title is up about 2.6 s; the scratch voice is quicker than the script, so the film runs 12:09, not 12:55.",
]

chapters = []
for n in sorted(VOICE):
    chapters.append({"n": n, "title": TITLES[n], "rate": RATES[n], "voice": VOICE[n], "shots": S[n]})
cut = {"about": "The animatic's cut plan, the one file edited by hand: run `tools/assemble.py time` after any change. "
                "Voice segments are SCRIPT_V2.md's VOICE paragraphs verbatim; holds are its written silences and beats "
                "(and a few added ones, each noted). Shots start at anchors on the voice clock (see tools/assemble.py).",
       "fps": 24, "gap": 0.35, "min_line": 0.6, "changes": CHANGES, "problems": PROBLEMS, "pieces": PIECES, "chapters": chapters}
open(f"{ROOT}/design/edit/cut.json", "w").write(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
print("wrote cut.json", sum(len(c["shots"]) for c in chapters), "shots")
