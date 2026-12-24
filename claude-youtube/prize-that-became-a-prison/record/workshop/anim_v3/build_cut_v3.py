"""Builds design/edit/cut_v3.json (animatic v3) from SCRIPT_V3, row by row. Run from the production folder.
The JSON it writes is the cut plan; this script is only the way it was first typed."""
import json, sys, copy
sys.path.insert(0, "tools")
sys.path.insert(0, "$WORK/anim_v3")
import assemble as A
from narr_v3 import N

V01 = "Tim Hunt, CECC hearing of 18 Sep 2024 (V01 not in hand: GPO transcript S5, shown as words, never voiced)"


def nar(ch, k):
    return {"id": f"{ch}.{k:02d}", "text": N[ch][k - 1]}


# v3.1: until V01 is in hand the narrator reads Tim's 2024 lines as quotes (the author, 28 Nov 2026), with a short
# lead-in the first time in a passage; each slot stays its own entry so his real voice can replace the read later.
LEADS = {"01.T1": "Her brother told the commission:", "01.T2": "He said:", "01.T3": "He told them:", "02.T1": "He went on:",
         "02.T4": "He said:", "02.T5": "He told them:", "03.T1": "He went on:", "03.T2": "He told the commission:",
         "05.T1": "He told the commission:", "06.T1": "He told them:", "07.T1": "He told the commission:", "07.T6": "He answered:"}
READ_SPEED = {"00": 1.0, "01": 1.0, "02": 1.0, "03": 1.0, "04": 1.0, "05": 1.0, "06": 1.0, "07": 0.88, "08": 0.80, "09": 0.81}
try:
    READS = json.load(open("audio/vo/scratch_v3/t24/reads.json"))
except FileNotFoundError:
    READS = {}


def t24(i, say, dur, keys=(), hold=None, rec_from=None, s5=""):
    c = {"keys": list(keys)}
    if hold:
        c["hold"] = hold
    if rec_from:
        c["rec_from"] = rec_from
    d = {"id": i, "t24": True, "say": say, "dur": dur, "who": V01 + (f", {s5}" if s5 else ""), "card": c,
         "read_speed": READ_SPEED[i[:2]]}
    if i in LEADS:
        d["read_lead"] = LEADS[i]
    r = READS.get(i)
    if r:                                      # the narrator's read: its length, quantised so the shift is whole frames
        import math
        d["read"] = r["file"]
        d["read_dur"] = r["duration"]
        step = (r["duration"] + 0.05 - dur) * FPS24
        d["dur_read"] = round(dur + math.ceil(step) / FPS24, 6)   # at least the read + 0.05 s; the old slot + whole frames
        d["words_t"] = r["words"]
    return d


FPS24 = 24


def real(i, clip, a, b, say, who, keys=(), after=None, card=True, wave=True):
    d = {"id": i, "real": clip, "in": a, "out": b, "say": say, "who": who}
    if card:
        d["card"] = {"keys": list(keys), **({} if wave else {"wave": False})}
    if after is not None:
        d["after"] = after
    return d


def hold(i, secs, note, silence=None):
    d = {"id": i, "hold": secs, "note": note}
    if silence:
        d["silence"] = silence
    return d


def wt(text, dur, word, nth=1):
    """The time of a word in a t24 card: as the narrator's read has it (v3.1), else as tools/assemble.py spreads it."""
    r = next((x for x in READS.values() if x["say"] == text), None)
    ws = r["words"] if r else A.spread_words(text, dur)
    k = 0
    for w, t in ws:
        if A.norm(w) == A.norm(word):
            k += 1
            if k == nth:
                return t
    raise KeyError(word)


def P(i, at, plate, **kw):
    return {"id": i, "at": at, "plate": plate, **kw}


def PC(i, at, piece, **kw):
    return {"id": i, "at": at, "piece": piece, **kw}


def G(i, at, **kw):
    return {"id": i, "at": at, "ground": True, "card": True, **kw}


def PH(i, at, photo, **kw):
    return {"id": i, "at": at, "photo": photo, **kw}


# the real clips' crop windows (source pixels, 16:9): every bug, lower third, seal and nameplate out of frame
IN1 = [200, 50, 760]        # official 2026 feed: Tim, medium close; the seal (x 1100+) and the man beside him (x < 230) out
IN1b = [222, 62, 700]       # the same, pushed
IN1w = [150, 0, 980]        # wider, for the screen and the room
IN13 = [99, 40, 820]       # C-SPAN: the upper frame only (the bug sits at y 600+), the man beside him out
IN13b = [124, 52, 770]
IN14g = [51, 60, 1150]     # NBC 2024, Gene: above the lower third (y 880+) and the bug
IN14gb = [100, 85, 1060]
IN15 = [45, 20, 1500]       # NBC 2026, Tim: above the lower third (y 880+)
IN15b = [110, 50, 1400]
H24 = [480, 40, 960]        # NBC's frame of the 2024 hearing: Tim's head and shoulders, above the nameplate (y 612+) and the banner
H24m = [420, 0, 1060]
H24c = [560, 70, 800]


def h24(i, at, crop=H24, still=True, src=103.6, **kw):
    """Tim at the 2024 hearing (NBC's frame of the CECC feed, IN-14 98.3-104.5): the stand-in picture for V01."""
    d = {"id": i, "at": at, "clip": "IN-14", "src": src, "crop": crop, "grade": "testimony", "card": True,
         "angle": None, "note": "Stand-in for V01 (the official 2024 stream): NBC's frame of the hearing, muted; his words as a card."}
    if still:
        d["still"] = True
    d.update(kw)
    if d["angle"] is None:
        del d["angle"]
    return d


chapters = []

# ======================================================================================== 00 The same question
c = "00"
T1 = "She was asked if the luggage belonged to her, to which she responded 'yes.'"
T2 = "She stated that she was asked multiple times, and each time she stated 'yes,' not knowing drugs were in the lining of the purses."
voice = [hold("00.pre", 1.3, "the display settles; no voice, no music"),
         nar(c, 1), nar(c, 2), nar(c, 3), nar(c, 4), nar(c, 5),
         t24("00.T1", T1, 6.2, keys=["yes."], s5="l.666-667"),
         hold("00.h1", 0.8, "silence at his full stop: the first sound drop", silence="room"),
         t24("00.T2", T2, 10.2, keys=["yes,"], s5="l.667-669"),
         nar(c, 6), nar(c, 7), nar(c, 8), nar(c, 9), nar(c, 10),
         hold("00.h2", 1.5, "the second sound drop", silence="room"),
         nar(c, 11), nar(c, 12), nar(c, 13),
         real("00.R1", "IN-1", 0.0, 3.78, "I see a woman whose physical and mental condition has deteriorated.",
              "Tim Hunt, CECC hearing, September 2026, official feed (IN-1 0.00-3.78); gate G1 fallback B", keys=["deteriorated."], after=0.0),
         hold("00.h3", 1.0, "the freeze: 1.0 s of digital silence", silence="digital"),
         nar(c, 14),
         hold("00.h4", 3.0, "the freeze held; the score enters from nothing"),
         hold("00.h5", 3.5, "the title")]
y1 = wt(T1, 6.2, "yes.")
y2 = wt(T2, 10.2, "yes,")
ln = wt(T2, 10.2, "lining")
shots = [
    PC("00-01", "00.pre", "scale", sfx=[{"name": "sfx_scale_beep", "at": "00.pre+1.25"}]),
    P("00-02", "00.01@0.45", "checkin_hall/scale", move="in", anim="ANIMATED BEAT: the bags onto the scale (Eevee)"),
    P("00-03", "00.02", "checkin_hall/shoulder", move="in", pct=0.04, sfx=[{"name": "sfx_booklet_slide", "at": "00.02@0.5"}]),
    P("00-04", "00.02@0.6", "checkin_hall/shoulder", zoom=[1.75, 1.82], c=[0.43, 0.74],
      angle="checkin_hall insert: her hand sliding the booklet across the desk (fern's prop insert)"),
    P("00-05", "00.03", "checkin_hall/wide", move="in", type=[{"mode": "place_2014", "t0": 0.1}]),
    P("00-06", "00.03@0.45", "checkin_hall/profile", move="in"),
    P("00-06b", "00.03@0.75", "departure_gate/wide", move="in", pct=0.03),
    P("00-07", "00.04", "departure_gate/window", move="in", pct=0.03),
    P("00-08", "00.04@0.4", "departure_gate/seated_called", move="in", sfx=[{"name": "sfx_tannoy_near", "at": "00.04@0.3"}]),
    P("00-09", "00.05", "inspection_room/enter", move="in", sfx=[{"name": "sfx_door_steel", "at": "00.05+0.1"}]),
    P("00-10", "00.05@0.5", "inspection_room/two_shot_pre", move="in"),
    P("00-11", "00.T1", "inspection_room/wide_pre", move="in", card=True),
    P("00-11b", "00.T1@0.3", "inspection_room/tag", move="in", card=True),
    P("00-12", "00.T1@0.55", "inspection_room/dawn_close", move="in", card=True),
    PC("00-13", f"00.T1+{y1 - 0.08:.2f}", "yes", max=2.95, row="0:16 YES lands on his word"),
    P("00-14", "00.T2", "inspection_room/two_shot_pre", zoom=[1.5, 1.58], c=[0.66, 0.42], card=True,
      angle="inspection_room: the officers asking, close (reaction/OTS from behind Dawn)"),
    G("00-14b", "00.T2@0.2", seed=3),
    P("00-14c", f"00.T2+{y2 - 1.5:.2f}", "inspection_room/dawn_close", zoom=[1.45, 1.52], c=[0.55, 0.38], card=True,
      angle="inspection_room: Dawn's face, close (fern's reaction)"),
    PC("00-15", f"00.T2+{y2 - 0.08:.2f}", "yes", **{"in": 3.0}, max=4.0, row="0:23 the second YES, harder, tighter"),
    P("00-16", f"00.T2+{y2 + 0.95:.2f}", "inspection_room/handbags", move="in", card=True),
    PC("00-17", f"00.T2+{ln - 0.1:.2f}", "flash", max=1.0, sfx=[{"name": "sfx_zip", "at": f"00.T2+{ln:.2f}"}], row="red seam 1 s"),
    P("00-18", f"00.T2+{ln + 0.9:.2f}", "evidence_table/seam", move="in", pct=0.05, card=True),
    P("00-18b", "00.06", "inspection_room/overhead", move="in"),
    P("00-19", "00.07", "void_stage/dawn", move="in"),
    P("00-19b", "00.07@0.55", "void_stage/divide", move="in"),
    P("00-20", "00.08", "hotel_room/overhead_pre", move="in"),
    P("00-21", "00.08@0.55", "hongkong_street/window", move="in"),
    P("00-22", "00.09", "inspection_room/match", zoom=[1.0, 1.03]),
    P("00-23", "00.09$-0.2", "void_stage/bags", **{"continue": "00-22"}),
    P("00-24", "00.11", "courtroom/wide", move="lock"),
    P("00-24b", "00.11@0.25", "courtroom/bench", move="in"),
    P("00-25", "00.11@0.5", "void_stage/dawn_high", move="in", type=[{"mode": "death_2017", "t0": 0.0}],
      sfx=[{"name": "sfx_impact_low", "at": "00.11@0.5"}]),
    P("00-26", "00.12", "void_stage/cell_dawn", move="in"),
    P("00-27", "00.13", "prison_exterior/tower", move="in"),
    P("00-28", "00.13@0.45", "hearing_room/witness", zoom=[1.18, 1.24], c=[0.5, 0.36],
      angle="hearing_room witness_match: the Tim statue framed exactly as the official 2026 feed frames him (IN-1), for the match cut"),
    {"id": "00-29", "at": "00.R1", "clip": "IN-1", "sync": "00.R1", "crop": IN1, "crop1": IN1b, "freeze": "00.R1$+0.22",
     "card": {"maxw": 700}, "row": "0:58 the real man; FREEZE on his full stop (fallback B)"},
    PC("00-30", "00.h5", "title", row="the title, 3.5 s"),
]
chapters.append({"n": c, "title": "The same question", "rate": 165, "voice": voice, "shots": shots})

# ======================================================================================== 01 It all started
c = "01"
T1 = "It all started when my sister was tricked into believing she had won a contest."
T2 = "She received an email stating that she had won an all-expenses-paid trip to Hong Kong. She didn't believe it at first, but checked on the company and believed they were legitimate."
T3 = "She was in Hong Kong for 9 days and she told me that the organizers treated her well."
voice = [t24("01.T1", T1, 6.0, keys=["tricked", "won a contest."], s5="l.647-648"),
         nar(c, 1), nar(c, 2), nar(c, 3), nar(c, 4), nar(c, 5),
         t24("01.T2", T2, 12.6, keys=["all-expenses-paid trip"], s5="l.648-651"),
         nar(c, 6), nar(c, 7),
         real("01.R1", "IN-14", 50.22, 57.42, "She said I checked on the internet and it's allegedly reported to be a legitimate company.",
              "Gene Hunt, NBC 5 Chicago, 19 Sep 2024 (IN-14 50.22-57.42)", keys=["legitimate company."]),
         nar(c, 8), nar(c, 9),
         t24("01.T3", T3, 7.0, hold="treated her well", s5="l.652-653"),
         hold("01.h1", 1.2, "his held words alone: 1.2 s of digital silence", silence="digital")]
shots = [
    h24("01-01", "01.T1", crop=H24m, type=[{"mode": "place", "hash": "a=SEPTEMBER+18,+2024&pos=tc&y=0.13&shade=1", "t0": 0.15}],
        card={"ya": 760}),
    P("01-02", "01.T1@0.48", "chicago_night/wide", move="in", pct=0.03, card={"ya": 760},
      type=[{"mode": "chapter", "hash": "n=01&title=It+all+started", "t0": 0.0}]),
    P("01-03", "01.01", "chicago_night/window", move="in"),
    P("01-04", "01.01@0.55", "chicago_night/profile", move="in", parallax=False,
      angle="chicago_night profile_match: Dawn's statue at the glass, her head where it sits in the family photograph, for the match cut"),
    PH("01-05", "01.02", "06_dawn_family_holiday.jpg", zoom=[2.3, 1.12], c=[0.47, 0.36],
       note="P03 is not in hand: its fallback P12 (the holiday photo of the same three). Never named on screen."),
    PH("01-06", "01.02@0.36", "04_dawn_flight_attendant_uniform.jpg", zoom=[1.25, 1.32], c=[0.5, 0.33],
       deviation="Added: the family's photograph of Dawn in uniform on 'A former flight attendant' (claim 21 cites it), 1.5 s."),
    P("01-07", "01.02@0.56", "evidence_table/motifs", move="in"),
    P("01-08", "01.02@0.8", "evidence_table/motifs", zoom=[1.8, 1.9], c=[0.36, 0.42],
      angle="evidence_table motifs insert: the pencils and the fashion sketches, close"),
    P("01-09", "01.03", "tim_desk/desk", move="in"),
    P("01-09b", "01.03@0.22", "tim_desk/window", move="in"),
    P("01-10", "01.03@0.45", "evidence_table/entries", move="in"),
    P("01-11", "01.03@0.75", "evidence_table/entries", zoom=[1.7, 1.78], c=[0.45, 0.52],
      angle="evidence_table entries insert: the entry forms and the pen, close"),
    P("01-12", "01.04", "home/dining_family", move="in", pct=0.03, sound="the domestic tick (Gene's clock) for the first time"),
    P("01-12b", "01.04@0.15", "home/dining_family", zoom=[1.55, 1.6], c=[0.48, 0.62],
      angle="home dining_family insert: the hands and the plates on the warm table"),
    PC("01-13", "01.04@0.3", "doc_gene"),
    P("01-14", "01.04@0.62", "home/dining_family", zoom=[1.7, 1.78], c=[0.66, 0.45],
      angle="home dining_family: close on Gene at the head of the table (and a reverse on Tim)"),
    P("01-15", "01.04@0.82", "home/dining_family", zoom=[1.6, 1.66], c=[0.3, 0.42]),
    P("01-16", "01.05", "home/kitchen", move="in"),
    {"id": "01-17", "at": "01.05@0.45", "screen": "home/kitchen_over", "tex": {"file": "out/gfx/screen/email.mp4", "src": 0.4, "crop": [0, 30, 1500, 937]},
     "zoom": [1.05, 1.35], "focus_uv": [0.42, 0.3], "sfx": [{"name": "sfx_mail_chime", "at": "01.05@0.5"}],
     "row": "the prize email on Dawn's own laptop (the generic inbox, gfx/screen.html; its prize line is S1's 'a cash prize')"},
    G("01-18", "01.T2", seed=11),
    P("01-18b", "01.T2@0.25", "evidence_table/laptop", move="in", card=True),
    G("01-18c", "01.T2@0.45", seed=14),
    PC("01-19", f"01.T2+{wt(T2, 12.6, 'checked'):.2f}", "search", max=5.5),
    P("01-20", f"01.T2+{wt(T2, 12.6, 'believed'):.2f}", "home/kitchen_over", move="in", card=True,
      anim="ANIMATED BEAT: the hand typing (Cycles close-up)"),
    PC("01-21", "01.06", "doc_cash"),
    {"id": "01-24", "at": "01.07", "screen": "home/tv", "tex": {"clip": "IN-14", "src": 51.0, "still": True, "crop": [51, 60, 1150, 647]},
     "zoom": [1.0, 1.15], "focus_uv": [0.62, 0.4], "sound": "the domestic tick",
     "row": "Gene's NBC interview on the TV in the family home (held still, cropped above the lower third and the bug), then full frame"},
    {"id": "01-25", "at": "01.R1", "clip": "IN-14", "sync": "01.R1", "crop": IN14g, "crop1": IN14gb, "card": {"maxw": 720},
     "row": "2:10 Gene's real face and voice, pushed in past NBC's lower third and bug"},
    P("01-26", "01.08", "evidence_table/passport", move="in"),
    PC("01-26b", "01.08@0.22", "doc_passport"),
    P("01-27", "01.08@0.55", "evidence_table/tickets", move="in", sfx=[{"name": "sfx_boarding_chime", "at": "01.08@0.85"}]),
    P("01-28", "01.09", "aircraft_cabin/window", move="in"),
    P("01-29", "01.09@0.55", "aircraft_cabin/over", move="in"),
    PC("01-30", "01.T3", "route_leg1"),
    P("01-30b", f"01.T3+{wt(T3, 7.0, 'she', 2) - 0.1:.2f}", "hongkong_street/dawn", zoom=[1.2, 1.25], c=[0.55, 0.5], parallax=False, card=True,
      anim="ANIMATED BEAT: Dawn walking in the Hong Kong rain (hongkong_street)"),
    P("01-31", f"01.T3+{wt(T3, 7.0, 'organizers') - 0.1:.2f}", "hongkong_street/wide", move="in", card=True),
]
chapters.append({"n": c, "title": "It all started", "rate": 155, "voice": voice, "shots": shots})

# ======================================================================================== 02 Once again, she agreed
c = "02"
T1 = "She went sightseeing, shopping, and started to trust the organizers who put together her trip."
T2 = "After exploring Hong Kong, she was asked if she wanted to visit mainland China. After her positive experience in Hong Kong, she agreed."
T3 = "She went to mainland China and traveled around for another 9 days."
T4 = "The organizers then asked if she wanted to visit Australia. Once again, she agreed."
T5 = "Before she left for her Australia trip, she was told that she also won some designer purses."
voice = [t24("02.T1", T1, 6.0, keys=["trust"], s5="l.653-654"),
         t24("02.T2", T2, 9.0, keys=["she agreed."], s5="l.655-657"),
         t24("02.T3", T3, 4.8, s5="l.657-658"),
         nar(c, 1),
         t24("02.T4", T4, 5.6, keys=["Once again,", "she agreed."], s5="l.659-660"),
         nar(c, 2),
         hold("02.h0", 1.0, "inspection_room empty, 1.2 s with the end of the line"),
         t24("02.T5", T5, 7.0, keys=["designer purses."], hold="some designer purses", s5="l.660-661"),
         hold("02.h1", 1.2, "his held words alone: 1.2 s of digital silence", silence="digital")]
shots = [
    P("02-01", "02.T1", "hongkong_street/dawn", move="in", parallax=False, card=True,
      type=[{"mode": "chapter", "hash": "n=02&title=Once+again,+she+agreed", "t0": 0.0}],
      anim="ANIMATED BEAT: Dawn walking in the Hong Kong rain"),
    P("02-02", "02.T1@0.5", "hongkong_street/window", move="in", card=True),
    G("02-02b", "02.T1@0.8", seed=15),
    P("02-03", "02.T2", "hotel_room/window", move="in", card=True),
    G("02-04", f"02.T2+{wt(T2, 9.0, 'after', 2) - 0.1:.2f}", seed=12),
    P("02-05", "02.T3", "aircraft_cabin/window", zoom=[1.35, 1.4], c=[0.62, 0.42], card=True,
      angle="aircraft_cabin: Dawn at the window, close (a second cabin angle)"),
    PC("02-06", f"02.T3+{wt(T3, 4.8, 'traveled') - 0.1:.2f}", "route_mainland", max=4.4),
    PC("02-07", "02.01", "email", **{"in": 0.4}, max=3.5),
    P("02-08", "02.01@0.3", "evidence_table/tickets", move="in"),
    P("02-09", "02.01@0.6", "hongkong_street/wide", zoom=[1.3, 1.36], c=[0.5, 0.5]),
    P("02-10", "02.01@0.82", "hongkong_street/dawn", zoom=[1.35, 1.4], c=[0.58, 0.5], parallax=False),
    PC("02-11", "02.T4", "route_mainland", **{"in": 4.3}),
    G("02-12", f"02.T4+{wt(T4, 5.6, 'once') - 0.15:.2f}", seed=13),
    P("02-13", "02.02", "train/rack", move="in"),
    P("02-14", "02.02@0.45", "train/aisle", move="in"),
    P("02-15", "02.02@0.82", "inspection_room/empty", move="lock"),
    G("02-16", "02.T5", seed=16),
    P("02-16b", "02.T5@0.25", "hotel_room/overhead", move="in", card=True),
    P("02-17", f"02.T5+{wt(T5, 7.0, 'she', 2) - 0.1:.2f}", "evidence_table/purses", move="in", pct=0.04, card=True),
]
chapters.append({"n": c, "title": "Once again, she agreed", "rate": 155, "voice": voice, "shots": shots})

# ======================================================================================== 03 Trusting the organizers
c = "03"
T1 = "Trusting the organizers, she took the purses and packed them in luggage given to her by the organizers."
T2 = "It was at the airport, waiting to board her Australia flight,"
voice = [t24("03.T1", T1, 7.4, keys=["Trusting the organizers,"], s5="l.661-663"),
         nar(c, 1), nar(c, 2), nar(c, 3), nar(c, 4), nar(c, 5),
         hold("03.h1", 1.6, "the highlighted word does the work (third pass: the spoken 'Even.' is cut)"),
         nar(c, 6), nar(c, 7),
         t24("03.T2", T2, 4.6, hold="her Australia flight", s5="l.663-664"),
         hold("03.h2", 1.2, "his held words alone: 1.2 s of digital silence", silence="digital")]
shots = [
    P("03-01", "03.T1", "hotel_room/overhead_pre", move="in", card=True,
      type=[{"mode": "chapter", "hash": "n=03&title=Trusting+the+organizers", "t0": 0.0}]),
    P("03-02", "03.T1@0.5", "hotel_room/pack", move="in", card=True,
      angle="hotel_room accept, re-rendered: Dawn with the tote in her hands; the plate in hand shows the tote mustard (the cognac tote never reads mustard), so the packing plate stands in"),
    P("03-03", "03.01", "hotel_room/overhead_pre", zoom=[1.5, 1.56], c=[0.55, 0.45]),
    PC("03-04", "03.01@0.18", "doc_market"),
    P("03-04b", "03.01@0.5", "leather_market/stall", move="in"),
    P("03-05", "03.01@0.75", "leather_market/stall", zoom=[1.5, 1.56], c=[0.72, 0.35],
      angle="leather_market purchase insert: the extra bag and the hands only (the purchase plate shows an organizer's face, which the script rules out)"),
    P("03-06", "03.02", "hotel_room/pack", move="in", sfx=[{"name": "sfx_zip", "at": "03.02@0.2"}]),
    P("03-07", "03.02@0.5", "baggage_belt/overhead", move="in", anim="ANIMATED BEAT: the bags along the belt"),
    P("03-08", "03.03", "checkin_hall/wide", move="in"),
    PC("03-09", "03.03@0.62", "scale", sfx=[{"name": "sfx_scale_beep", "at": "03.03@0.62+1.25"}], row="the cold open's first frame, exactly"),
    P("03-10", "03.04@0.5", "checkin_hall/shoulder", move="in", pct=0.04),
    PC("03-11", "03.05", "doc_fee"),
    PC("03-12", "03.06", "scale", **{"in": 2.0}),
    PC("03-13", "03.06@0.14", "yes", **{"in": 0.4}, max=2.5),
    P("03-14", "03.06@0.3", "hotel_room/pack", zoom=[1.4, 1.45], c=[0.45, 0.5]),
    {"id": "03-15", "at": "03.06@0.48", "screen": "tim_desk/monitor", "tex": {"file": "out/gfx/screens/s1_p1-1.png", "crop": [0, 530, 993, 640]},
     "zoom": [1.0, 1.3], "focus_uv": [0.5, 0.45], "row": "his own statement (S1 p. 1, the story of the trip) on Tim's desk monitor; the birth date and the salutation are above the crop"},
    PC("03-16", "03.07", "trace", sfx=[{"name": "sfx_seam_click", "at": "03.07@0.9"}]),
    PC("03-17", "03.07@0.55", "cutaway", max=4.6),
    G("03-17b", "03.T2", seed=17),
    P("03-18", "03.T2@0.45", "baggage_belt/curtain", move="in", card=True, anim="ANIMATED BEAT: the bags ride into the dark"),
]
chapters.append({"n": c, "title": "Trusting the organizers", "rate": 155, "voice": voice, "shots": shots})

# ======================================================================================== 04 Yes
c = "04"
T1 = "that she was called by airport security."
voice = [t24("04.T1", T1, 2.8, keys=["airport security."], s5="l.664-665"),
         nar(c, 1),
         hold("04.h1", 1.2, "YES in silence", silence="room"),
         nar(c, 2),
         hold("04.h2", 1.0, "YES again, harder, in silence", silence="room"),
         nar(c, 3), nar(c, 4),
         hold("04.h3", 1.0, "silence", silence="room"),
         nar(c, 5), nar(c, 6), nar(c, 7),
         hold("04.h4", 0.6, "a beat on the closed folder (third pass)"),
         nar(c, 8), nar(c, 9), nar(c, 10), nar(c, 11), nar(c, 12)]
shots = [
    P("04-01", "04.T1", "departure_gate/seated_called", move="in", pct=0.03, card=True,
      type=[{"mode": "chapter", "hash": "n=04&title=Yes", "t0": 0.0}]),
    P("04-02", "04.01", "inspection_room/enter", move="in", sfx=[{"name": "sfx_door_steel", "at": "04.01+0.05"}]),
    P("04-03", "04.01@0.35", "inspection_room/wide_pre", move="in"),
    P("04-04", "04.01@0.7", "inspection_room/two_shot_pre", move="in"),
    PC("04-05", "04.h1", "yes", max=4.0),
    P("04-06", "04.03", "inspection_room/dawn_close", move="in"),
    P("04-07", "04.03@0.6", "inspection_room/tag", move="in"),
    P("04-08", "04.04", "inspection_room/handbags_touch", move="lock", anim="ANIMATED BEAT: the officer lifting the tote (Cycles close-up)"),
    PC("04-09", "04.05", "split_r7"),
    P("04-10", "04.06", "inspection_room/empty_ch05", move="in"),
    P("04-11", "04.06@0.4", "inspection_room/match", move="in", pct=0.02, type=[{"mode": "yes", "at": "04.06@0.52"}]),
    PC("04-12", "04.06@0.72", "split_r7", **{"in": 3.2}, max=2.38),
    P("04-13", "04.07", "inspection_room/overhead", move="in"),
    P("04-14", "04.h4", "detention_corridor/envelope_high", move="in", parallax=False,
      angle="evidence_table folder (NEW prop and camera): a plain grey card folder, closed, no text, no seal; the envelope stands in"),
    PC("04-16", "04.09", "doc_foot"),
    PC("04-17", "04.10", "route_split"),
    P("04-18", "04.11", "inspection_room/empty_ch05", zoom=[1.3, 1.35], c=[0.5, 0.55]),
    P("04-18b", "04.11@0.32", "detention_corridor/corridor", move="in", type=[{"mode": "place", "hash": "a=2014", "t0": 0.2}],
      anim="ANIMATED BEAT: dust in the corridor light"),
    PC("04-19", "04.11@0.56", "doc_denies"),
    P("04-20", "04.12", "inspection_room/empty", move="lock"),
    P("04-21", "04.12@0.5", "detention_corridor/door", move="in", sfx=[{"name": "sfx_door_far", "at": "04.12@0.7"}],
      anim="ANIMATED BEAT: the cell door closing"),
]
chapters.append({"n": c, "title": "Yes", "rate": 155, "voice": voice, "shots": shots})

# ======================================================================================== 05 It wasn't enough
c = "05"
T1 = "I hope you can see that something like this could happen to a lot of people."
voice = [nar(c, 1), nar(c, 2),
         hold("05.h1", 2.2, "the marker reaches 'it wasn't enough'"),
         hold("05.h2", 1.0, "the empty pool: a sound drop", silence="room"),
         nar(c, 3),
         hold("05.h3", 3.0, "the calendar, the institutional tick alone"),
         nar(c, 4), nar(c, 5),
         t24("05.T1", T1, 6.2, keys=["a lot of people."], hold="a lot of people", s5="l.670-671"),
         hold("05.h4", 1.2, "his held words: 1.2 s of digital silence", silence="digital")]
shots = [
    P("05-01", "05.01", "detention_corridor/door", zoom=[1.25, 1.3], c=[0.5, 0.5], type=[{"mode": "chapter", "hash": "n=05&title=It+wasn%27t+enough", "t0": 0.0}]),
    P("05-02", "05.01@0.55", "detention_corridor/chair", move="in"),
    PC("05-03", "05.02@0.2", "doc_enough"),
    P("05-04", "05.h2", "void_stage/pool", move="in", parallax=False),
    P("05-05", "05.03@0.34", "visiting_room/empty", move="in"),
    P("05-06", "05.03@0.84", "void_stage/pool", zoom=[1.3, 1.36], c=[0.5, 0.62], parallax=False),
    PC("05-07", "05.h3", "calendar", max=7.5),
    P("05-08", "05.04@0.4", "baggage_belt/overhead", move="in"),
    P("05-09", "05.05", "hongkong_street/wide", move="in"),
    h24("05-10", "05.T1", crop=H24, card=True),
    G("05-11", "05.T1@0.45", seed=18),
]
chapters.append({"n": c, "title": "It wasn't enough", "rate": 150, "voice": voice, "shots": shots})

# ======================================================================================== 06 Found guilty
c = "06"
T1 = "After her trial she was found guilty and received the 'death penalty with 2-year reprieve.'"
T2 = "She was duped. She was scammed! She trusted the wrong people! She doesn't deserve this! My sister is trusting and believes that people are good."
voice = [t24("06.T1", T1, 6.0, keys=["found guilty"], s5="l.675-676"),
         t24("06.T2", T2, 10.8, keys=["duped.", "scammed!", "the wrong people!", "doesn't deserve this!"], s5="l.676-678"),
         nar(c, 1), nar(c, 2), nar(c, 3), nar(c, 4), nar(c, 5),
         hold("06.h1", 0.6, "(beat)"),
         nar(c, 6),
         hold("06.h2", 2.0, "total silence", silence="digital"),
         nar(c, 7)]
shots = [
    P("06-01", "06.T1", "courtroom/wide", move="lock", card=True, type=[{"mode": "chapter", "hash": "n=06&title=Found+guilty", "t0": 0.0}]),
    P("06-02", f"06.T1+{wt(T1, 6.0, 'death') - 0.1:.2f}", "void_stage/dawn_close", move="in", pct=0.03,
      type=[{"mode": "death_2017", "t0": 0.0}], sfx=[{"name": "sfx_impact_low", "at": f"06.T1+{wt(T1, 6.0, 'death'):.2f}"}]),
    h24("06-03", "06.T2", crop=H24m, still=False, src=98.4),
    G("06-04", "06.T2@0.33", seed=19),
    h24("06-05", "06.T2@0.68", crop=H24c, still=False, src=100.9),
    P("06-05b", "06.01", "void_stage/dawn_close", move="in", pct=0.02),
    PC("06-06", "06.01@0.87-5.95", "casefile", max=9.5, deviation="The text system's case file (the type test's look 2, which the author loved) carries 'a suspended death sentence ... reduced to life' in place of the sentence typed beside Dawn: DEATH, WITH A TWO-YEAR REPRIEVE struck and LIFE on 'life'. It shows the family's photograph of Dawn in uniform (the type test's crop) and only sourced facts: Chicago, a former flight attendant, arrested 2014."),
    P("06-07", "06.01@0.92", "courtroom/dock", move="in"),
    P("06-08", "06.02", "prison_exterior/wall", move="in"),
    P("06-09", "06.02@0.5", "prison_exterior/wall", zoom=[1.4, 1.46], c=[0.55, 0.45], angle="prison_exterior: the wall close, the rain on concrete"),
    P("06-10", "06.03", "baggage_belt/belt", move="in"),
    P("06-10b", "06.03@0.55", "baggage_belt/overhead", zoom=[1.4, 1.46], c=[0.4, 0.45]),
    P("06-11", "06.04", "courtroom/bench", move="in"),
    P("06-12", "06.04@0.55", "detention_corridor/envelope_high", move="in", parallax=False,
      angle="evidence_table folder (NEW prop and camera), its second use; the envelope stands in"),
    P("06-13", "06.05", "void_stage/dawn_close", move="lock"),
    P("06-14", "06.07", "prison_exterior/tower", move="in"),
]
chapters.append({"n": c, "title": "Found guilty", "rate": 150, "voice": voice, "shots": shots})

# ======================================================================================== 07 Locked up as well
c = "07"
T1 = "After my visit to her, I updated my father on her condition. I had to leave out some details of her physical appearance"
T2 = "because my dad is 91 and has recently been diagnosed with cancer. I wanted to avoid giving him an additional shock."
T3 = "In a strange way, my dad is locked up as well. He is worried that with all this, he's not going to live long enough to see his daughter free and safe."
T4 = ("And in this handwritten letter, she refused the surgery. And she said, and I'm going to quote this to bring some of her own words to this hearing: "
      "'I, Dawn Michelle, refuse to take the surgery and will hold China liable for all the consequences from August 11, 2021, in regard to my tumor and safety of my life.'")
T5 = "Gentlemen, this isn't political for me and my family. I'm just asking you, as a brother, just bring my sister home. Do whatever it takes; just bring her home."
T6 = "After this hearing I don't believe it would be advisable for me to go and visit my sister again."
voice = [nar(c, 1), nar(c, 2), nar(c, 3), nar(c, 4),
         t24("07.T1", T1, 9.0, hold="her physical appearance", s5="l.694-696"),
         hold("07.h1", 1.2, "his held words alone: 1.2 s of digital silence", silence="digital"),
         t24("07.T2", T2, 8.6, keys=["additional shock."], s5="l.696-697"),
         t24("07.T3", T3, 12.8, keys=["locked up as well."], s5="l.704-706"),
         t24("07.T4", T4, 23.0, rec_from="I, Dawn Michelle", s5="l.717-722"),
         t24("07.T5", T5, 13.5, keys=["just bring my sister home.", "just bring her home."], hold="just bring her home", s5="l.732-734"),
         hold("07.h2", 1.0, "held on him after the last word: a sound drop", silence="room"),
         nar(c, 5),
         t24("07.T6", T6, 7.4, s5="l.1273-1274"),
         hold("07.h3", 1.5, "room tone")]
colon = wt(T4, 23.0, "I,") - 0.4
shots = [
    P("07-01", "07.01", "prison_exterior/gate", move="in", type=[{"mode": "chapter", "hash": "n=07&title=Locked+up+as+well", "t0": 0.0}]),
    P("07-02", "07.02", "visiting_room/wide", move="in", note="Known problem: the visiting room plates still have the short-sleeved top."),
    P("07-03", "07.02@0.5", "visiting_room/glass", move="in"),
    P("07-04", "07.03", "void_stage/cell_floor", move="in", parallax=False),
    PC("07-05", "07.03@0.2", "doc_health"),
    P("07-05b", "07.03@0.5", "void_stage/cell_dawn", move="in", parallax=False),
    P("07-06", "07.03@0.78", "void_stage/cell_close", move="in"),
    PC("07-07", "07.04", "doc_work"),
    G("07-07b", "07.T1", seed=20),
    P("07-08", "07.T1@0.45", "home/dining_gene", move="in", pct=0.04, card=True, sound="the domestic tick"),
    G("07-09", "07.T2", seed=21),
    P("07-10", "07.T2@0.5", "home/dining_gene", zoom=[1.6, 1.68], c=[0.66, 0.4], card=True,
      angle="home dining_gene: Gene alone in the cold light, a second angle (never close on his face)"),
    G("07-11", "07.T3", seed=23),
    P("07-11b", "07.T3@0.3", "home/chair_gene", move="lock", card=True),
    PC("07-12", "07.T3@0.5", "father", max=7.0),
    h24("07-13", "07.T4", crop=H24m),
    G("07-13b", "07.T4@0.18", seed=24),
    P("07-14", f"07.T4+{colon:.2f}", "void_stage/pool", move="in", pct=0.03, parallax=False, card={"x": 140, "ya": 760}),
    h24("07-15", "07.T5", crop=H24, still=False, src=98.4),
    h24("07-16", "07.T5@0.3", crop=H24c),
    G("07-17", "07.T5@0.62", seed=22),
    P("07-18", "07.05", "prison_exterior/gate", zoom=[1.3, 1.36], c=[0.5, 0.6]),
    P("07-19", "07.05@0.6", "evidence_table/passport", zoom=[1.3, 1.36], c=[0.55, 0.45]),
    G("07-20", "07.T6", seed=25),
    h24("07-21", "07.T6@0.55", crop=H24m),
]
chapters.append({"n": c, "title": "Locked up as well", "rate": 145, "voice": voice, "shots": shots})

# ======================================================================================== 08 An American of Americans
c = "08"
voice = [nar(c, 1), nar(c, 2), nar(c, 3),
         real("08.R1", "IN-14", 135.76, 144.54, "I will get my daughter back as I'm talking to you. She will return to me.",
              "Gene Hunt, NBC 5 Chicago, 19 Sep 2024 (IN-14 135.76-144.54)", keys=["She will return to me."], after=0.5),
         nar(c, 4), nar(c, 5), nar(c, 6),
         hold("08.h1", 2.0, "total silence: no score, no room tone", silence="digital"),
         nar(c, 7),
         hold("08.h2", 1.5, "room tone returns"),
         real("08.R3", "IN-16", 177.8, 195.6167, "My dad passed in January and I promised him that I was going to bring her home. And I want to keep that promise to him so he can rest in peace.",
              "Tim Hunt, Reuters, May 2026 (IN-16 177.80-195.62; 'peace.' ends at 195.52, after the 193.9 the script gives)", keys=["I promised him", "rest in peace."]),
         nar(c, 8),
         real("08.R2", "IN-15", 63.44, 71.62, "I visited her two years ago and I was shocked two years ago. And I visited her a couple months ago and I'm even more shocked.",
              "Tim Hunt, NBC 5 Chicago, 25 Sep 2026 (IN-15 63.44-71.62)", keys=["even more shocked."])]
shots = [
    P("08-01", "08.01", "home/dining_gene", move="in", pct=0.04, type=[{"mode": "chapter", "hash": "n=08&title=An+American+of+Americans", "t0": 0.0}],
      note="Gene's photograph (P07) is not in hand: its fallback, home dining_gene."),
    P("08-02", "08.01@0.4", "home/blinds", move="in", parallax=False),
    P("08-03", "08.01@0.7", "home/chair_gene", zoom=[1.3, 1.36], c=[0.62, 0.45]),
    PC("08-04", "08.02", "doc_fire"),
    P("08-05", "08.03", "void_stage/dawn_high", move="in"),
    P("08-06", "08.R1", "home/chair_gene", move="lock", card=True, sound="his room; the domestic tick"),
    {"id": "08-07", "at": "08.R1+5.1", "clip": "IN-14", "sync": "08.R1", "crop": IN14g, "crop1": IN14gb, "card": {"maxw": 720},
     "row": "10:26 the real Gene in sync for 'She will return to me'"},
    P("08-08", "08.R1+7.78", "home/dining_gene", zoom=[1.45, 1.5], c=[0.62, 0.42], card=True,
      deviation="NBC's report cuts to the photograph of Dawn with an unidentified man (photo 05) at 143.7 s, under 'to me': the film cuts away to Gene's statue at 143.55 s, so that man is never shown as anyone."),
    P("08-09", "08.04", "tim_desk/letters", move="in", type=[{"mode": "place", "hash": "a=2025&pre=MAY", "t0": 0.2}],
      sfx=[{"name": "sfx_pen_paper", "at": "08.04+0.4"}]),
    P("08-10", "08.04@0.45", "tim_desk/desk", move="in",
      angle="evidence_table page with H.R. 5491's first page (a U.S. government work: fetch the PDF), both names lit as printed"),
    P("08-11", "08.04@0.75", "tim_desk/window", move="in"),
    P("08-12", "08.05", "detention_corridor/door", move="in", pct=0.03),
    P("08-13", "08.06", "home/dining_gene", move="in", pct=0.03),
    P("08-14", "08.06@0.25", "home/chair_gene", zoom=[1.0, 1.02], parallax=False),
    P("08-15", "08.06@0.62", "home/chair", **{"continue": "08-14"}, type=[{"mode": "date_gene", "t0": 0.15}], row="on 'died', the same frame empty"),
    P("08-16", "08.07", "void_stage/chair", move="in", pct=0.03),
    P("08-16b", "08.R3", "void_stage/chair", zoom=[1.12, 1.2], c=[0.52, 0.5], card={"maxw": 900},
      note="Tim's promise begins while Reuters shows family photographs (one of them photo 05): his voice plays over the empty chair until Reuters cuts to him."),
    {"id": "08-16c", "at": "08.R3+9.95", "clip": "IN-16", "sync": "08.R3", "crop": [354, 30, 720], "crop1": [376, 40, 690], "card": {"maxw": 560},
     "row": "11:10 Tim's promise, the Reuters interview in his white hoodie, pushed in to a medium close-up (no Reuters graphics); never the Nelson Wells parts"},
    P("08-17", "08.08", "prison_exterior/gate", move="in", type=[{"mode": "place", "hash": "a=2026&pre=JULY", "at": "08.08@0.2"}]),
    {"id": "08-18", "at": "08.R2+4.46", "clip": "IN-15", "sync": "08.R2", "crop": IN15, "crop1": IN15b, "card": {"maxw": 560},
     "row": "11:19 the real Tim in sync, pushed in past NBC's lower third"},
]
chapters.append({"n": c, "title": "An American of Americans", "rate": 135, "voice": voice, "shots": shots})

# ======================================================================================== 09 When?
c = "09"
WHEN = [["“When?”", "key"], ["She wants a date.", "mono"], ["A date when she will be released.", "mono"],
        ["“I don’t know.”", "mono"], ["“I don’t have a date.”", "mono"], ["“I can’t give you a date.”", "mono"]]
voice = [nar(c, 1), nar(c, 2), nar(c, 3), nar(c, 4), nar(c, 5),
         hold("09.h1", 1.6, "the cold open's frozen frame; “When?” types on, in silence but the tick"),
         nar(c, 6),
         hold("09.h1b", 9.0, "the rest of his written lines type on, the frame still frozen"),
         hold("09.h2", 3.0, "the institutional tick alone"),
         nar(c, 7),
         hold("09.h3", 2.0, "the handset on its hook: a sound drop", silence="room"),
         real("09.R1", "IN-1", 4.80, 9.06, "I see a woman who continues to hold on to the hope that one day she will be free.",
              "Tim Hunt, CECC hearing, September 2026, official feed (IN-1 4.80-9.06)", keys=["she will be free."]),
         nar(c, 8), nar(c, 9), nar(c, 10),
         real("09.R2", "IN-13", 160.42, 182.46,
              "There are no happy stories I can tell you about reunification. There is no story about our father caring for my sister after she came home. There is no story about Dawn rebuilding her life. There is no story about Dawn getting better and moving forward because she is not home. It has been 12 years. 12 years.",
              "Tim Hunt, CECC hearing, September 2026, C-SPAN's recording (IN-13 160.42-182.46; gate G6 fallback)",
              keys=["no happy stories", "reunification.", "no story", "12 years."], after=0.0),
         hold("09.h4", 5.0, "no voice after his: WHEN? held, the drone resolves on one warm note; 2 s of silence at the very end")]
typed = {"page": "quote", "mode": "typed", "t0": 0.0,
         "plan": {"x": 140, "y0": 300, "size": 46, "column": 0.85,
                  "typed": [{"text": WHEN[0][0], "style": "key", "at": "09.h1+0.3", "cps": 14},
                            {"text": WHEN[1][0], "at": "09.06", "cps": 30},
                            {"text": WHEN[2][0], "at": "09.h1b+0.4", "cps": 30},
                            {"text": WHEN[3][0], "at": "09.h1b+2.6", "cps": 30},
                            {"text": WHEN[4][0], "at": "09.h1b+4.4", "cps": 30},
                            {"text": WHEN[5][0], "at": "09.h1b+6.4", "cps": 30}]}}
shots = [
    {"id": "09-01", "at": "09.01", "clip": "IN-1", "src": 20.7, "crop": IN1w, "crop1": [190, 20, 920], "grade": "archive",
     "type": [{"mode": "chapter", "hash": "n=09&title=When%3F", "t0": 0.0}, {"mode": "place", "hash": "a=2026&pre=SEPTEMBER", "at": "09.01@0.4"}],
     "note": "The 2026 hearing muted under the narrator, in a pause where he reads (IN-1 9.15-10.8)."},
    {"id": "09-02", "at": "09.02", "screen": "home/tv", "tex": {"clip": "IN-1", "src": 9.15, "crop": [150, 0, 980, 551]},
     "zoom": [1.0, 1.3], "focus_uv": [0.55, 0.4], "row": "the 2026 hearing on the TV in the family home (real media inside the set; the seal out of the crop)"},
    P("09-03", "09.03", "visiting_room/reverse", move="in", parallax=False),
    P("09-04", "09.03@0.55", "visiting_room/reverse", zoom=[1.55, 1.62], c=[0.42, 0.42], parallax=False,
      angle="visiting_room: Tim through the glass, close, the handset at his ear (never Dawn's face)"),
    P("09-05", "09.04", "home/dining", move="in", pct=0.03),
    {"id": "09-06", "at": "09.04@0.55", "screen": "home/tv", "tex": {"clip": "IN-1", "src": 20.7, "crop": [150, 0, 980, 551]},
     "zoom": [1.1, 1.0], "focus_uv": [0.55, 0.4], "row": "'no father to spare': the hearing playing on in the empty family home"},
    P("09-07", "09.05", "visiting_room/glass", move="lock"),
    {"id": "09-08", "at": "09.h1", "clip": "IN-1", "src": 4.0, "still": True, "crop": IN1b, "type": [typed],
     "row": "12:02 the cold open's frozen frame, registered; his written lines type on (fallback B)"},
    P("09-09", "09.h2", "visiting_room/empty", zoom=[1.6, 1.64], c=[0.78, 0.42],
      angle="visiting_room clock (NEW camera on the ticks-only prop): no numerals, the second hand as a black overlay"),
    P("09-10", "09.07", "visiting_room/empty", move="in"),
    P("09-11", "09.07@0.7", "visiting_room/empty", zoom=[1.9, 1.95], c=[0.8, 0.45],
      angle="visiting_room insert: the handset on its hook"),
    {"id": "09-12", "at": "09.R1-0.45", "clip": "IN-1", "sync": "09.R1", "crop": IN1b, "crop1": [240, 70, 670], "card": {"maxw": 700},
     "row": "12:43 a straight cut back to the frozen frame, and it moves on his next sentence"},
    P("09-13", "09.08", "inspection_room/match", zoom=[1.0, 1.035], type=[{"mode": "yes", "at": "09.08$-0.3"}]),
    P("09-14", "09.09", "void_stage/bags", **{"continue": "09-13"}, type=[{"mode": "yes_when", "t0": 0.0}]),
    PH("09-16", "09.10", "06_dawn_family_holiday.jpg", room=None, zoom=[1.0, 1.01], c=[0.5, 0.5], parallax=False,
       note="P03 is not in hand: its fallback P12, full frame, still; the second and last use."),
    {"id": "09-17", "at": "09.R2", "clip": "IN-13", "sync": "09.R2", "crop": IN13, "crop1": IN13b, "card": {"maxw": 720},
     "row": "13:24 his heard words (C-SPAN's recording: G6 fallback, cropped above the bug)"},
    {"id": "09-18", "at": "09.R2+3.76", "screen": "home/tv", "tex": {"clip": "IN-13", "sync": "09.R2", "crop": [99, 40, 820, 461]},
     "zoom": [1.0, 1.08], "focus_uv": [0.6, 0.4], "angle": "home tim_head (NEW layout): Tim's statue in Gene's seat, two chairs empty, registered to dining_gene; until then his words play in sync on the family's TV",
     "row": "'There is no story about our father caring for my sister after she came home': his words on the TV in the family home, in sync"},
    {"id": "09-19", "at": "09.R2+8.66", "clip": "IN-13", "sync": "09.R2", "crop": IN13b, "crop1": [150, 64, 720], "card": {"maxw": 720}},
    P("09-20", "09.h4", "void_stage/bags", move="lock", type=[{"mode": "yes_when", "t0": 0.0, "tin": 3.0}],
      row="WHEN? held; the end screen sits beside the bags"),
]
chapters.append({"n": c, "title": "When?", "rate": 128, "voice": voice, "shots": shots})

# ---------------------------------------------------------------------------------------- pieces
base = json.load(open("design/edit/cut.json"))
pieces = copy.deepcopy(base["pieces"])
for k in pieces:
    if pieces[k].get("file", "") and not __import__("os").path.exists(pieces[k]["file"]):
        pieces[k]["file"] = None          # reel 7's clips are gone: re-rendered with the same tool into out/film/pieces
LEN = {"scale": 5.0, "flash": 1.2, "email": 7.5, "search": 5.5, "yes": 4.6, "title": 4.2, "route_leg1": 6.5, "route_mainland": 9.0,
       "route_split": 6.5, "trace": 4.5, "cutaway": 5.0, "split_r7": 10.5, "calendar": 7.5, "father": 8.5, "doc_gene": 8.5, "doc_fee": 8.5}
pieces["doc_enough"] = {"file": None, "about": "S1 p. 2, the emails line, then 'it wasn't enough' lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_enough.json"}}
pieces["doc_cash"] = {"file": None, "about": "S1 p. 1, 'she had won a cash prize' lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_cash.json"}}
pieces["doc_foot"] = {"file": None, "about": "S1 p. 1, footnote 1 (Qingdao; the discrepancy) lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_footnote.json"}}
pieces["doc_market"] = {"file": None, "about": "S1 p. 1, the Baiyun Leather Market lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_market.json"}}
pieces["doc_passport"] = {"file": None, "about": "S1 p. 1, the passport and the ticket lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_passport.json"}}
pieces["doc_denies"] = {"file": None, "about": "S1 p. 1, 'a charge she vehemently denies' lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_denies.json"}}
pieces["doc_health"] = {"file": None, "about": "S1 p. 2, the doctors' findings lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_health.json"}}
pieces["doc_work"] = {"file": None, "about": "S1 p. 2, 'she still has to work in the prison' lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_work.json"}}
pieces["casefile"] = {"file": None, "fixed": False, "about": "the text system's case file (gfx/typetest.html look 2): the photograph, the name, three facts, the sentence struck and LIFE at 6.0 s", "gen": {"tool": "canvas", "page": "gfx/typetest.html", "mode": "casefile"}}
pieces["doc_fire"] = {"file": None, "about": "S1 p. 2, the house fire lit", "gen": {"tool": "doc", "shot": "design/edit/shots/s1_fire.json"}}

y1_00 = wt("She was asked if the luggage belonged to her, to which she responded 'yes.'", 6.2, "yes.")
sound = {
    "about": "The score cues (audio/score/takes, the Lyria takes in tune; SCORE.md's motifs and arc) placed on v3's clock by "
             "anchor, each a window of a take: `from` seconds into it, entering from nothing over `fade_in` and rising, out "
             "over `fade_out` (0: a hard stop), set to `lufs` before the 8 dB duck under the voices (the voices sit at -18).",
    "tick_stops": "08.06@0.62",
    "tick_inst_shots": ["05-04", "05-06", "05-07", "08-16c", "09-08", "09-09", "09-16"],
    "score": [
        {"id": "SC00a", "take": "G1", "from": 3.9, "at": "00.pre+2.0", "to": f"00.T1+{y1_00 - 0.08:.2f}", "lufs": -34, "fade_in": 6, "fade_out": 0,
         "why": "a low D under the scale and the hall; the pulse enters as she is called aside; it stops dead on YES"},
        {"id": "SC00c", "take": "G1", "from": 42.5, "at": "00.T2", "to": "00.10$", "lufs": -32, "fade_in": 4, "fade_out": 0,
         "why": "the build from nothing under the second yes, the linings and the prize; cut dead on 'hers'"},
        {"id": "SC00c_drone", "file": "audio/sfx/sd_void_drone.flac", "at": "00.08", "to": "00.10$", "lufs": -36, "fade_in": 3, "fade_out": 0,
         "why": "the Void Stage drone joins, cut dead with the score"},
        {"id": "SC00d", "take": "G2", "from": 34.7, "at": "00.14", "to": "01.T1+4.0", "lufs": -25, "fade_in": 5, "fade_out": 3,
         "why": "enters from nothing under the freeze, very low, rises to its one peak on the title, carried over the cut into chapter 01"},
        {"id": "SC01", "take": "G3", "from": 0.0, "at": "01.01", "to": "01.09$", "lufs": -33, "fade_in": 3, "fade_out": 3,
         "why": "the prize motif, warm: Chicago, who she was, the email"},
        {"id": "SC02", "take": "G4", "from": 0.0, "at": "01.T3", "to": "02.02@0.85", "lufs": -33, "fade_in": 4, "fade_out": 0.3,
         "why": "eighteen days in motion, the tick; out on 'that room'"},
        {"id": "SC03", "take": "G5", "from": 10.0, "at": "02.T5", "to": "03.06@0.5", "lufs": -34, "fade_in": 4, "fade_out": 2,
         "why": "the gift: the same four notes turning cold"},
        {"id": "SC03b", "take": "G1", "from": 13.1, "at": "03.07", "to": "04.04$", "lufs": -33, "fade_in": 2, "fade_out": 0,
         "why": "the pulse returns at the belt and runs to the discovery; it stops for each silent YES"},
        {"id": "SC04b", "take": "G7", "from": 3.6, "at": "04.06", "to": "04.12$", "lufs": -38, "fade_in": 3, "fade_out": 2,
         "why": "two meanings, the disputed word: cold and still"},
        {"id": "SC06", "take": "G8", "from": 24.07, "at": "06.01", "to": "06.04$", "lufs": -35, "fade_in": 4, "fade_out": 3,
         "why": "the sentence: grave, thinning to one held note; out before 'Deceived.'"},
        {"id": "SC07", "take": "G9", "from": 0.05, "at": "07.02", "to": "07.T4", "lufs": -36, "fade_in": 5, "fade_out": 2,
         "why": "the wait: her health, the father; out for the letter (his words only)"},
        {"id": "SC08", "take": "G10", "from": 10.0, "at": "08.01", "to": "08.05$", "lufs": -36, "fade_in": 4, "fade_out": 3,
         "why": "the father; its last note rings out before 'On January 25th'"},
        {"id": "SC09a", "take": "G11", "from": 0.2, "at": "08.08", "to": "09.05$", "lufs": -37, "fade_in": 4, "fade_out": 0,
         "why": "Tim goes back; September; hard out before the frozen frame"},
        {"id": "SC09b_drone", "file": "audio/sfx/sd_void_drone.flac", "at": "09.08", "to": "09.09$", "lufs": -40, "fade_in": 2, "fade_out": 2,
         "why": "the opening drone returns, quiet, under the question turned"},
        {"id": "SC09c_drone", "file": "audio/sfx/sd_void_drone.flac", "from": 2.0, "at": "09.h4", "to": "09.h4+3.0", "lufs": -38, "fade_in": 0.5, "fade_out": 1.5,
         "why": "the drone under WHEN?"},
        {"id": "SC09c", "take": "G11", "from": 7.62, "at": "09.h4+0.3", "to": "09.h4+3.0", "lufs": -34, "fade_in": 0.05, "fade_out": 1.5,
         "why": "one warm note over the drone; gone before the last 2 s of silence"},
    ],
}

for k, L in LEN.items():
    pieces[k]["len"] = L
for k in ("doc_cash", "doc_foot", "doc_market", "doc_passport", "doc_denies", "doc_health", "doc_work", "doc_fire"):
    pieces[k]["len"] = 9.0
pieces["doc_enough"]["len"] = 9.0
pieces["casefile"]["len"] = 9.6

# ---------------------------------------------------------------------------------------- the camera (v3.1)
# The author: "the blender scene is still an image without the camera tilting". Every 3D shot gets a move chosen by
# its content and a speed in % of the frame's width a second, as shot_motion.py measures it (fern's ranges: 4-8 in the
# first three minutes and the fast montages, 2.5-4 in the story, 1.5-2.5 on the long emotional holds, never under 1.2).
BY_PLATE = {
    "checkin_hall/scale": "tilt_up", "checkin_hall/shoulder": "drift", "checkin_hall/wide": "pan_right",
    "checkin_hall/profile": "truck_left", "departure_gate/wide": "truck_right", "departure_gate/window": "truck_left",
    "departure_gate/seated_called": "push_in", "inspection_room/enter": "push_in", "inspection_room/two_shot_pre": "truck_right",
    "inspection_room/wide_pre": "crane_down", "inspection_room/tag": "drift", "inspection_room/dawn_close": "drift",
    "inspection_room/handbags": "truck_right", "evidence_table/seam": "push_in", "inspection_room/overhead": "pan_left",
    "void_stage/dawn": "tilt_up", "void_stage/divide": "pan_right", "hotel_room/overhead_pre": "pan_right",
    "hongkong_street/window": "truck_left", "courtroom/wide": "push_in", "courtroom/bench": "pan_left",
    "void_stage/dawn_high": "crane_down", "void_stage/cell_dawn": "push_in", "prison_exterior/tower": "crane_down",
    "hearing_room/witness": "push_in", "chicago_night/wide": "pan_right", "chicago_night/window": "truck_left",
    "chicago_night/profile": "drift", "evidence_table/motifs": "pan_right", "tim_desk/desk": "drift",
    "tim_desk/window": "truck_right", "evidence_table/entries": "push_in", "home/dining_family": "truck_left",
    "home/kitchen": "push_in", "evidence_table/laptop": "push_in", "home/kitchen_over": "drift",
    "evidence_table/passport": "push_in", "evidence_table/tickets": "pan_right", "aircraft_cabin/window": "truck_left",
    "aircraft_cabin/over": "push_in", "hongkong_street/dawn": "truck_right", "hongkong_street/wide": "push_in",
    "hotel_room/window": "truck_left", "train/rack": "truck_right", "train/aisle": "push_in",
    "inspection_room/empty": "pull_out", "hotel_room/overhead": "pan_left", "hotel_room/pack": "drift",
    "leather_market/stall": "truck_right", "baggage_belt/overhead": "pan_right", "baggage_belt/curtain": "push_in",
    "inspection_room/handbags_touch": "drift", "inspection_room/empty_ch05": "pan_left",
    "detention_corridor/envelope_high": "push_in", "detention_corridor/corridor": "truck_right",
    "detention_corridor/door": "push_in", "detention_corridor/chair": "truck_left", "void_stage/pool": "tilt_down",
    "visiting_room/empty": "truck_right", "void_stage/dawn_close": "drift", "courtroom/dock": "push_in",
    "prison_exterior/wall": "truck_left", "baggage_belt/belt": "push_in", "prison_exterior/gate": "crane_down",
    "visiting_room/wide": "pan_right", "visiting_room/glass": "drift", "void_stage/cell_floor": "tilt_up",
    "void_stage/cell_close": "pan_left", "home/dining_gene": "truck_right", "home/chair_gene": "drift",
    "home/blinds": "tilt_down", "tim_desk/letters": "push_in", "void_stage/chair": "push_in", "home/dining": "pan_left",
    "visiting_room/reverse": "drift", "evidence_table/purses": "truck_left", "inspection_room/match": "push_in",
}
BY_SHOT = {   # the inserts (a part of a plate, close) and the shots whose content asks for something else
    "00-04": "drift", "00-14": "pan_left", "00-14c": "drift", "00-28": "push_in", "01-08": "pan_right", "01-11": "push_in",
    "01-12b": "drift", "01-14": "drift", "01-15": "drift", "01-30b": "pan_right", "02-05": "push_in", "02-09": "pan_left",
    "02-10": "pan_right", "03-03": "pan_left", "03-05": "truck_left", "03-14": "drift", "04-18": "push_in",
    "05-01": "push_in", "05-06": "tilt_down", "06-09": "truck_right", "06-10b": "pan_left", "07-10": "drift",
    "07-18": "crane_down", "07-19": "push_in", "08-03": "drift", "08-08": "drift", "08-16b": "push_in", "09-04": "drift",
    "09-09": "push_in", "09-11": "push_in",
    "00-24": "push_in", "06-01": "push_in", "06-13": "drift", "04-08": "drift", "02-15": "pull_out", "04-20": "pull_out",
    "08-06": "drift", "07-11b": "push_in", "09-07": "drift", "09-20": "push_in",
    "04-14": "pan_right", "06-12": "pan_left",      # the envelope on the concrete: too smooth for a push to read
}
MATCH = {"00-22": [1.0, 1.09], "08-14": [1.0, 1.08], "09-13": [1.0, 1.14]}   # match-cut sources: a plain push, carried over the cut
HOLD = {"05-04", "05-06", "06-01", "06-02", "06-05b", "06-13", "07-11b", "07-14", "08-06", "08-13", "08-16", "08-16b", "09-20"}
KEEP_IN = ("evidence_table/", "tim_desk/letters", "detention_corridor/envelope_high", "laptop", "courtroom/wide",
           "void_stage/chair", "hearing_room/")
SPEED = {"fast": 5.5, "story": 3.2, "hold": 2.0}
MOTION = "$WORK/anim_v3/motion/"
try:
    GAIN = json.load(open(MOTION + "gain.json"))
    GAIN_MOVE = {k: v["move"] for k, v in json.load(open(MOTION + "sim2.json")).items()}
except FileNotFoundError:
    GAIN, GAIN_MOVE = {}, {}
try:
    PREV = {e["id"]: e for e in json.load(open("design/edit/EDL_v3.json"))["shots"]}
except (FileNotFoundError, KeyError):
    PREV = {}
AXIS = lambda m: "h" if m.split("_")[0] in ("pan", "truck") else "v" if m.split("_")[0] in ("tilt", "pedestal", "crane") else m
FLIP = {"left": "right", "right": "left", "up": "down", "down": "up"}
prev_mv = None
for ch in chapters:
    for sh in ch["shots"]:
        if "plate" not in sh:
            prev_mv = None
            continue
        if "continue" in sh:
            prev_mv = "push_in"
            continue
        if sh["id"] in MATCH:
            sh["zoom"] = MATCH[sh["id"]]
            sh.pop("move", None); sh.pop("pct", None)
            prev_mv = "push_in"
            continue
        if "zoom" in sh:                         # an insert: its framing stays, the move starts from it
            sh["z"] = sh.pop("zoom")[0]
        sh.pop("pct", None)
        mv = BY_SHOT.get(sh["id"]) or BY_PLATE[sh["plate"]]
        if prev_mv and AXIS(mv) == AXIS(prev_mv) and AXIS(mv) in ("h", "v") and mv.split("_")[-1] == prev_mv.split("_")[-1]:
            mv = mv.rsplit("_", 1)[0] + "_" + FLIP[mv.split("_")[-1]]          # neighbours go opposite ways
        elif mv == prev_mv == "push_in" and not any(k in sh["plate"] for k in KEEP_IN) and sh["id"] not in HOLD:
            mv = "pull_out"
        elif mv == prev_mv == "pull_out":
            mv = "push_in"
        e = PREV.get(sh["id"], {})
        cls = "hold" if sh["id"] in HOLD else "fast" if ch["n"] in ("00", "01", "02") or e.get("duration", 9) < 1.7 else "story"
        sh["move"], sh["speed"], sh["pace"] = mv, SPEED[cls], cls
        if sh["id"] in GAIN and mv == GAIN_MOVE.get(sh["id"], mv):
            sh["gain"] = GAIN[sh["id"]]      # this plate's own response to the move, from sampled frames (sim_motion.py)
        prev_mv = mv

cut = {
    "about": "Animatic v3's cut plan (SCRIPT_V3, fern's method: design/REFERENCE_DECISION.md), the one file edited by hand: run "
             "`<gfx python> tools/assemble.py time --cut design/edit/cut_v3.json` after any change. Voice: the narrator's lines "
             "verbatim (Kokoro scratch, audio/vo/scratch_v3), real voices from the clips in hand (`real`), Tim's 2024 lines as "
             "words only (`t24`: V01 is not in hand), holds as written. Shots start at anchors on that clock.",
    "version": "animatic_v3",
    "paths": {"edl_json": "design/edit/EDL_v3.json", "edl_md": "design/edit/EDL_v3.md", "film": "out/film/animatic_v3_1.mp4",
              "srt": "out/film/animatic_v3_1.srt", "shots": "out/film/shots_v3", "sheets": "out/film/sheets_v3",
              "lines": "audio/vo/scratch_v3/lines.json", "mix": "out/audio/mix_v3.wav"},
    "fps": 24, "gap": 0.35, "min_line": 0.6, "parallax": {"k": 1.0},
    "pieces": pieces, "chapters": chapters, "sound": sound,
    "changes": [
        "v3.1 camera (28 Nov 2026, the author: 'the blender scene is still an image without the camera tilting'): every 3D shot has a `move` chosen by its content (push_in, pull_out, pan, tilt, truck, pedestal, crane, drift) and a `speed` in % of the frame's width a second as shot_motion.py measures it (`pace`: fast 5.5 in the first three minutes and the fast montages, story 3.2, hold 2.0 on the verdict, Gene's death and the empty chair), planned by tools/assemble.py plan_move on the depth parallax, eased with no stall; neighbouring shots go opposite ways. The match-cut sources keep a plain push carried over the cut.",
        "v3.1 narration (28 Nov 2026, new sources): 1:24 'She loved entering sweepstakes with their mother, he told Reuters.'; 5:17 'What her brother and the authorities both say: ...'; 13:13 'As of November 2026, Dawn Michelle Hunt is still in prison in China. Her family, and the State Department, are still calling for her release on humanitarian grounds.' Re-voiced with Kokoro am_michael at their chapters' speeds and ASR-checked.",
        "v3.1 (28 Nov 2026): the 2024 lines are read by the narrator as quotes (see the fallbacks); Tim's promise from the Reuters report (IN-16) plays at 11:10 after 'He never saw Dawn come home.' and 1.5 s of silence, over the empty chair until Reuters cuts to him, then on him in a medium close-up. Every changed slot moved the rest of the film by whole frames, so unchanged shots kept their renders.",
        "Third pass (28 Nov 2026, the author's outside review) applied: 2:00 is one line ('His written statement calls the prize cash.') over the lit page, and the cut goes straight back to the ticket; the spoken 'Even.' is cut and the lit word holds 1.6 s in silence; 4:57-5:21 is one explanation named as unresolved (a 0.6 s beat on the folder, then Australia against Qingdao on his page, 'He doesn't know why. Neither do we.'); 'We won't recreate it.' is cut; Gene's death is the date alone, without the 494 days; the airport line is tightened; the relay line is cut, so Tim's ending comes about 11 s sooner and nothing follows him but YES turning to WHEN?.",
        "Real media inside the cut, not only in its slots: S1 (Tim's 2024 written statement) is lit on the evidence table wherever the narration says 'Tim wrote' or 'he said' of something he wrote (the passport and ticket, the Baiyun market, the fee, the denial, the doctors' findings, the work, the fire), so the documents carry their own share of the runtime.",
        "The hold device as designed: on a statue plate his last words stay alone, low on the frame, through 1.2 s of digital silence; on real footage a dead freeze (00-29).",
        "Chapter supers are SCRIPT_V3's chapter titles in the new text system (the chapter mode of gfx/type.html); dates and places as story type over the establishing shot of each scene.",
        "The cards' line breaks and key words are set per line in the cut plan (`card.keys`); time words (years, dates) take the one accent automatically.",
    ],
    "fallbacks": [
        "G1 (the frame lines not heard): fallback B. The cold open freezes IN-1 on his full stop after 'deteriorated' (IN-1 0.00-3.78, frozen at 4.0 s, mouth closed) and the narrator says 'His written statement says she keeps asking him the same question.' At 12:02 the same frozen frame returns, registered, and the 'When?' passage (S2 as written) types on in the mono while the narrator reads only 'She wants a date.'; at 12:43 the frame moves on his next sentence (IN-1 4.80-9.06).",
        "G2 ('false hopes' not heard): the narrator's row, 'When he tells her that, he wrote, she becomes angry. All of this, she says, has only filled her head with false hopes.', over the handset on its hook.",
        "G3 (V01, the 2024 stream, not in hand): v3.1 (the author, 28 Nov 2026) has the narrator read all 22 of Tim's 2024 lines as quotes, in their places and order, the GPO transcript's words exactly (S5), with a short lead-in the first time in a passage ('Her brother told the commission:', 'He said:'), and the kinetic caption on screen in sync with the read (its words timed from the read by the recogniser). Never an imitation of Tim: the narrator's own voice. Each line stays its own slot (audio/vo/scratch_v3/t24/<id>.wav), so his real voice can replace the read without a re-cut. Where the script shows the 2024 stream, the picture is NBC 5 Chicago's frame of the same hearing (IN-14 98.3-104.5), muted.",
        "G4 (rights): the NBC clips (IN-14, IN-15) and the C-SPAN clip (IN-13) are used for this internal animatic, cropped so no lower third, station bug or C-SPAN bug is ever in frame; their licences are still needed before publication (else the ↳ rows: drop 2:08-2:18, the Tribune line at 10:26, the S2 paraphrase at 11:19).",
        "G4 (photographs): P03 (1991) is not in hand, so its fallback P12, the holiday photograph of the same three (photo 06), at 1:14 and 13:13; Gene's photograph (P07) is not in hand, so home dining_gene at 9:57. The family's permission is still needed for every photograph.",
        "G6 (the 2026 closing lines from the official feed): C-SPAN's IN-13 160.42-182.46, cropped to the upper frame (its bug and the nameplate cutaway never in frame); the man beside Tim is cropped out and never named.",
        "H.R. 5491's first page and the S7 release are not in hand (10:35): Tim's desk stands in, logged as an asset wanted.",
    ],
}
json.dump(cut, open("design/edit/cut_v3.json", "w"), indent=1, ensure_ascii=False)
print("shots", sum(len(c["shots"]) for c in chapters), "segments", sum(len(c["voice"]) for c in chapters))
