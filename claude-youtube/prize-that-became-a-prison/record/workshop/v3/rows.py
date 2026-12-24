# Rows of SCRIPT_V3, with timing computed from word counts.
# kind: vo (narrator), tim (Tim Hunt's real recorded voice), hold (no voice).
# Narrator rates per chapter; Tim 2024 at 150 wpm (measured 151 in the catalogue), 2026 at 125 wpm (he spoke slowly).

VO_RATE = {"00": 165, "01": 155, "02": 155, "03": 155, "04": 155, "05": 150, "06": 150, "07": 145, "08": 135, "09": 128}
TIM24, TIM26 = 151, 125
BREATH = 0.35
COLD_BREATH = 0.25

CH = {
 "00": ("The same question", "Cold open"),
 "01": ("It all started", ""),
 "02": ("Once again, she agreed", ""),
 "03": ("Some designer purses", ""),
 "04": ("Yes", ""),
 "05": ("It wasn't enough", ""),
 "06": ("Found guilty", ""),
 "07": ("Locked up as well", ""),
 "08": ("Not on the flight", ""),
 "09": ("When?", ""),
}

V01 = "CECC hearing of 18 Sep 2024, official stream (V01)"
V03 = "CECC hearing of 22 Sep 2026, official stream (V03)"

R = []
def vo(ch, id, text, pic, snd="", arch="", gap=None, rate=None):
    gap = gap if gap is not None else (COLD_BREATH if ch == "00" else BREATH)
    R.append(dict(ch=ch, id=id, kind="vo", text=text, pic=pic, snd=snd, arch=arch, gap=gap, rate=rate))
def tim(ch, id, quote, src, pic, snd="", note="", year=2024, gap=None, rate=None, held=False, heldtext=None):
    gap = gap if gap is not None else (COLD_BREATH if ch == "00" else BREATH)
    R.append(dict(ch=ch, id=id, kind="tim", text=quote, src=src, pic=pic, snd=snd, note=note, year=year, gap=gap, rate=rate, held=held, heldtext=heldtext))
def hold(ch, id, secs, what, pic, snd=""):
    R.append(dict(ch=ch, id=id, kind="hold", secs=secs, text=what, pic=pic, snd=snd, gap=0))

# ---------------------------------------------------------------- 00
c = "00"
hold(c, "c00_open", 1.3, "(no voice: the display settles)",
     "checkin_hall `scale` piece (built, EDL 00-01): the bar fills; OVERWEIGHT lands at 1.25 s in its own glow",
     "Belt motor; terminal room tone at about -32 LUFS; one soft beep at 1.25 s. No music.")
vo(c, "c00_fee1", "The bags are overweight.", "the same piece, OVERWEIGHT lit")
vo(c, "c00_fee2", "There's a small fee. She pays it.",
   "checkin_hall `shoulder`: her hand slides the booklet across the desk, push 4 %", "Paper on laminate")
vo(c, "c00_name", "Dawn Michelle Hunt, from Chicago, on a trip she thinks she's won.",
   "checkin_hall `wide`, TYPE 2014 / CHINA low left on the dark wall (28-frame fade, 22-frame rise); cut on \"on a trip\" to `profile`",
   "A far tannoy")
vo(c, "c00_called", "Waiting to board, she's called aside.",
   "departure_gate `seated_called`: her head lifts",
   "The tannoy closer, words indistinct; a low pulse enters from nothing at about 70 bpm")
vo(c, "c00_relay", "Her brother told lawmakers what she told him.",
   "inspection_room `enter`", "A steel door; the pulse")
tim(c, "c00_yes1", "She was asked if the luggage belonged to her, to which she responded 'yes.'",
    "S5 l.666-667", "inspection_room `wide_pre` (two closed bags on the steel, the officers, Dawn), cut to `dawn_close` (calm, her hand on the case handle); on his \"yes\", cut to inspection_room `match`, the two bags frontal. TYPE: YES lands on the dark wall above the bags on his word. No picture of him: no camera was in that room.",
    "His voice cleaned, its room kept; the pulse ducks to -30 LUFS under him and stops dead on \"yes\"",
    note="V01 est 52:36 (check on the transcript panel)")
hold(c, "c00_drop1", 0.8, "(silence)", "inspection_room `match`, YES held", "Room tone only, -38 LUFS: the first sound drop")
tim(c, "c00_yes2", "She stated that she was asked multiple times, and each time she stated 'yes,' not knowing drugs were in the lining of the purses.",
    "S5 l.667-669", "On his second \"yes\": YES again, harder, the frame tighter (the `yes` piece from 3.0 s). Cut to inspection_room `handbags`, the three bags closed under the troffer. On \"lining\": the red trace along one seam for 1.0 s (the `flash` piece), gone with the cut, the film's first red. Cut to evidence_table `seam`, slow push.",
    "A dry, close zip on the red; a low drone rises from nothing", note="V01, same breath as above")
vo(c, "c00_meth", "Methamphetamine, authorities say.", "evidence_table `seam`, the push continues")
vo(c, "c00_noidea", "Her family says she had no idea.", "void_stage `dawn`: the long-sleeved uniform, alone in the beam", "The drone")
vo(c, "c00_prize", "She thought the handbags were a prize.", "hotel_room `overhead_pre`: the three gifts on the bedspread")
vo(c, "c00_hers", "The luggage was hers.", "inspection_room `match`; on \"hers\", a straight match cut on the two bags, registered to the pixel, to void_stage `bags`: the room vanishes around them")
vo(c, "c00_not", "The drugs, she said, were not.", "void_stage `bags` in the beam", "Drone and pulse cut dead on \"not\"")
hold(c, "c00_drop2", 1.5, "(silence)", "void_stage `bags`", "-40 LUFS: the second sound drop")
vo(c, "c00_death", "Three years later, a court sentences her to death, with a two-year reprieve.",
   "courtroom `wide`, locked; cut on \"death\" to void_stage `dawn_high`. TYPE: DEATH SENTENCE / 2017 in the dark beside the pool",
   "Room tone; one low, plain impact on \"death\"")
vo(c, "c00_life", "Today, she is serving life.", "void_stage `dawn_high`")
vo(c, "c00_2026", "Twelve years on, he told a congressional commission this.",
   "prison_exterior `tower`; cut on \"he told\" to hearing_room `witness_match` (NEW camera): the statue of Tim at the witness table, framed exactly as the 2026 stream frames him, slow push",
   "Rain and wind, then a large quiet room")
tim(c, "c00_same", "And she keeps asking me the same question.",
    "S2 l.62", "MATCH CUT on the table edge and the microphone, registered, from the statue to the REAL 2026 stream: Tim at the witness table, medium close, in sync. The first sight of the real man; the statue is not seen again. FREEZE on his face at a natural rest, mouth closed: the film's held sentence.",
    "The hearing's own room sound; on the freeze, 1.0 s of digital silence", year=2026,
    note="V03, about 1.7-2.0 min into his statement (est). GATE G1: confirm he spoke this sentence as written", gap=0, held=True,
    heldtext="Held: the frame freezes on \"question\" and does not move again until chapter 09, where the same sentence plays from its first word and runs on")
hold(c, "c00_freeze", 3.0, "(hold: the frozen frame)", "the freeze held",
     "1.0 s of digital silence, then the score enters from nothing, very low, and rises slowly")
hold(c, "c00_title", 3.5, "(no voice)", "Straight cut to void_stage `bags`. TITLE: THE PRIZE THAT BECAME A PRISON, held 3.5 s",
     "The score keeps rising; straight cut to chapter 01 with the score carried over (no flash-forward montage)")

# ---------------------------------------------------------------- 01
c = "01"
tim(c, "c01_start", "It all started when my sister was tricked into believing she had won a contest.",
    "S5 l.647-648", "REAL 2024 stream: Tim at the witness table, in sync for the first 2 s. TYPE: SEPTEMBER 18, 2024 low on the dark of the frame; chapter super \"It all started\". Cut mid-sentence to chicago_night `wide`.",
    "The hearing room; the score carried from the title, low", note="V01 est 51:18. The first sound after the title is the voice the freeze cut off")
vo(c, "c01_chicago", "Before China, there was Chicago.",
   "chicago_night `profile_match` (NEW pose and camera): Dawn's statue at the glass, her head placed where it sits in the photograph; MATCH CUT to the real family photograph, Dawn with her mother and older brother in Chicago in 1991",
   "City through glass; spare piano", arch="Photo P03 (Hunt family, published via Reuters and NBC News, 14 May 2026). Family permission first; fallback P12 (holiday photo, same three)")
vo(c, "c01_who", "Dawn was a daughter and a sister. A former flight attendant. An artist who loved fashion, and travel.",
   "the photograph: a slow pull back from Dawn's face reveals her mother and Tim on \"a daughter and a sister\"; cut to evidence_table `motifs`",
   arch="P03 continued")
vo(c, "c01_trust", "Her brother remembers her as intelligent, and trusting. She and their mother liked to enter sweepstakes, he told Reuters.",
   "evidence_table `entries`", "Pencils, paper")
vo(c, "c01_police", "She came from a family of Chicago police officers. Her father, Gene, served thirty-two years. Tim served twenty-eight. Their mother and three uncles had been officers too, the commission was told.",
   "home `dining_family`: warm, Gene at the head of the table, Tim beside him (the chair planted for chapter 08); slow push",
   "Low room; a soft domestic clock tick, heard for the first time (Gene's clock)")
vo(c, "c01_email", "In 2014, an email told her she'd won.",
   "home `kitchen`, cut to evidence_table `screen`: the generic inbox (invented client, no brand)", "One muted chime")
tim(c, "c01_trip", "She received an email stating that she had won an all-expenses-paid trip to Hong Kong. She didn't believe it at first, but checked on the company and believed they were legitimate.",
    "S5 l.648-651", "evidence_table `pair` (NEW state): left sheet, S1 p. 1 with \"she had won a cash prize\" lit; right sheet, his spoken words typing as he says them (30 characters a second, cinema serif)",
    "Paper; his voice", note="V01 est 51:20. Left sheet: S1 p. 1 l.15-16")
vo(c, "c01_two", "On paper, the prize is cash. Out loud, it's a trip. Two versions of one email, both from her brother. It won't be the last time.",
   "`pair`, slow push to the two lit phrases side by side")
vo(c, "c01_ticket", "She sent them her passport details, he wrote. They sent her a ticket.",
   "evidence_table `passport`, cut to `tickets` (one blank pass: S1 says \"a ticket\")", "Paper; a boarding chime",
   arch="S1 p. 1 l.18-19 (not lit: a voice line)")
vo(c, "c01_true", "The first part of the promise was true.", "aircraft_cabin `window`", "Engine hum")
tim(c, "c01_hk", "She was in Hong Kong for 9 days and she told me that the organizers treated her well. She went sightseeing, shopping, and started to trust—",
    "S5 l.652-654", "route.html `leg1`: Chicago to Hong Kong, 9 DAYS; cut on \"she told me\" to the real Hong Kong photograph (CC0, conformed, drift under 5 %); cut on \"sightseeing\" to hongkong_street `wide`. HOLD: \"started to trust\" stays alone in the story type, low on the dark of the plate",
    "Street, trams, rain on awnings; on the hold, 1.2 s of digital silence", note="V01 est 51:36", held=True)
hold(c, "c01_h1", 1.2, "(hold)", "hongkong_street `wide`, the held words", "Digital silence")

# ---------------------------------------------------------------- 02
c = "02"
tim(c, "c02_resume", "the organizers who put together her trip.", "S5 l.654",
    "hongkong_street `company`: Dawn walking away with two men, all three from behind; chapter super \"Once again, she agreed\"",
    "The street returns on his syllable", note="V01, the same sentence resumed")
tim(c, "c02_agree1", "After exploring Hong Kong, she was asked if she wanted to visit mainland China. After her positive experience in Hong Kong, she agreed.",
    "S5 l.655-657", "hotel_room `window` (the chapter 03 layout of COVERAGE: only her suitcase in the room)", "Air conditioner, the city far below")
tim(c, "c02_nine", "She went to mainland China and traveled around for another 9 days.", "S5 l.657-658",
    "route.html `mainland`: MAINLAND CHINA, ABOUT 9 MORE DAYS; cut to train `seat`", "Rails")
vo(c, "c02_chain", "The email became a ticket. The ticket became a city. And the city became a relationship.",
   "cut on each noun (as EDL 02-08): evidence_table `screen` (the email), `tickets`, hotel_room `window`, hongkong_street `company`")
tim(c, "c02_agree2", "The organizers then asked if she wanted to visit Australia. Once again, she agreed.", "S5 l.659-660",
    "route.html: the dashed line toward Australia draws and never turns solid", "The travel pad")
vo(c, "c02_step", "Each time, she said yes. And each yes took her a step closer to that room.",
   "train `rack`; on \"that room\", a straight cut to inspection_room `empty` for 1.2 s")
tim(c, "c02_won", "Before she left for her Australia trip, she was told that she also won—", "S5 l.660-661",
    "evidence_table `purses`, slow push. HOLD: \"she also won\" alone in the story type",
    "The travel pad drops out on the hold; 1.2 s of digital silence", note="V01 est 52:09", held=True)
hold(c, "c02_h2", 1.2, "(hold)", "evidence_table `purses`, the held words", "Digital silence")

# ---------------------------------------------------------------- 03
c = "03"
tim(c, "c03_resume", "some designer purses. Trusting the organizers, she took the purses and packed them in luggage given to her by the organizers.",
    "S5 l.661-663", "chapter super \"Some designer purses\" lands as he says the words, over evidence_table `purses`; cut to hotel_room `accept` (Dawn on the edge of the bed, the tote in her hands)",
    "A soft room", note="V01, resumed. Spoken: \"luggage given to her\"; written (S1): \"purchased an additional bag\"")
vo(c, "c03_market", "Her luggage was already full, he wrote. So she went with some of the people who organized her trip to the Baiyun Leather Market, and the organizers bought her an extra bag.",
   "hotel_room `overhead_pre` (one closed case, three gifts, no extra bag), cut to leather_market `wide`, `stall`, `purchase`",
   "Market, metal shutters", arch="S1 l.28-31 (voice only)")
vo(c, "c03_two", "Two pieces of luggage. Both checked in her name.", "hotel_room `pack`, cut to baggage_belt `overhead`", "Zips; belt rollers")
vo(c, "c03_scale", "At the check-in desk, the scale said what you already know.",
   "checkin_hall `wide`; straight cut to the cold open's first frame exactly, the `scale` piece", "The same beep as 0:00")
vo(c, "c03_paid", "Overweight. She paid the fee.", "`scale`, OVERWEIGHT lit; cut to checkin_hall `shoulder` (the cold open's shot of her hand)", "Paper on laminate")
vo(c, "c03_even1", "\"She even paid a small excess weight fee,\" he wrote.",
   "evidence_table `page`: S1 p. 1 l.36-37 lit by the marker wipe, which stops on \"even\"", "Paper",
   arch="S1 p. 1 l.36-37")
hold(c, "c03_beat", 0.8, "(beat)", "the page, tight on \"even\"")
vo(c, "c03_even2", "Even.", "the page, tight on \"even\"")
vo(c, "c03_ours", "The fee. The yes. The bags she packed. Every one of those details, we have from her brother.",
   "the page: a slow pull back from \"even\" to the whole sheet (the birth date and the salutation stay soft)")
vo(c, "c03_seam", "Whatever was sewn into those linings was now checked in her name.",
   "evidence_table `purses`: the red line traces the seam in full (the `trace` piece), the cut-away opens and closes (the `cutaway` piece); red's last appearance. Cut to baggage_belt `curtain`",
   "A small metallic click as the cut-away closes; the pulse returns under the belt")
tim(c, "c03_board", "It was at the airport, waiting to board her—", "S5 l.663-664",
    "baggage_belt `curtain`: the bags ride into the dark. HOLD: \"waiting to board her\" alone in the story type",
    "On the hold, 1.2 s of digital silence", note="V01 est 52:25", held=True)
hold(c, "c03_h3", 1.2, "(hold)", "baggage_belt `curtain`, the held words", "Digital silence")

# ---------------------------------------------------------------- 04
c = "04"
tim(c, "c04_resume", "Australia flight, that she was called by airport security.", "S5 l.664-665",
    "departure_gate `seated_called` (the cold open's shot, held longer); chapter super \"Yes\"", "The tannoy, muffled")
vo(c, "c04_ask1", "In the room, the officers ask whether the bags are hers.", "inspection_room `enter`, cut to `wide_pre`, then `two_shot_pre`", "A steel door; the pulse returns")
hold(c, "c04_yes1", 1.2, "(silence)", "inspection_room `match`: YES lands on the dark wall in its cold-open place, with no voice under it", "Room tone only. His voice is absent on purpose: the type alone answers")
vo(c, "c04_ask2", "They ask again.", "the same frame, tighter")
hold(c, "c04_yes2", 1.0, "(silence)", "YES again, harder, in silence")
vo(c, "c04_reason", "She has no reason to say anything else. They're her bags.", "inspection_room `dawn_close`")
vo(c, "c04_find", "Then they find what's inside the linings.", "inspection_room `handbags_touch`", "Hard stop at \"linings\"")
hold(c, "c04_stop", 1.0, "(silence)", "inspection_room `handbags_touch`, locked", "Silence, 1 s")
vo(c, "c04_two", "Two conversations, in one room. Dawn believes she is identifying her luggage. The officers are investigating drug smuggling.",
   "the split frame (built, EDL 04-10): evidence_table `purses` left, inspection_room `handbags` right, the cut-away reopening on the right; no headings",
   "Room tone")
vo(c, "c04_same", "The same room. The same bags. The same word. Two different meanings.",
   "cut on each phrase (as EDL 04-11 to 04-13): `empty_ch05`, `match` (YES on \"the same word\"), the split frame again")
vo(c, "c04_kilos", "More than two kilograms of methamphetamine, about four and a half pounds, authorities say.",
   "inspection_room `overhead`: the discovery from above")
vo(c, "c04_folder", "We haven't seen the court's record of the case.",
   "evidence_table `folder` (NEW prop and camera): a plain grey card folder, closed, no text, no seal; slow push. First of its two uses",
   "Paper; the room tone thins")
vo(c, "c04_word", "And one word in his account doesn't fit. It's the word his sentence stopped just short of.",
   "the folder, then evidence_table `page_foot`: the foot of S1 p. 1")
vo(c, "c04_fn", "Australia, she told him. But a journalist, he wrote, said a court record has her on an internal flight, to Qingdao.",
   "S1 p. 1, footnote 1 lit by the marker wipe, slow push", "Paper", arch="S1 p. 1, footnote 1 (l.45-46); the same words in his prepared statement, S5 l.2409-2412")
vo(c, "c04_dunno", "\"I don't know the reason for this discrepancy.\" Neither do we.",
   "route.html `split`: from the mainland, two dashed lines, one to Australia and one to Qingdao; neither turns solid. Nothing red on the map")
vo(c, "c04_fact", "Not in dispute: drugs were found in luggage she had checked. She was arrested and charged with smuggling, a charge her brother says she vehemently denies.",
   "inspection_room `empty_ch05`, cut to detention_corridor `corridor`; TYPE: 2014 on the dark", "Room tone")
vo(c, "c04_end", "The trip ended in that room. The case was only beginning.",
   "inspection_room `empty` on the first sentence; detention_corridor `door` on the second, a door closing far down the corridor",
   "The door; the institutional tick begins, dry and slow: Dawn's clock", gap=1.5)

# ---------------------------------------------------------------- 05
c = "05"
vo(c, "c05_years", "She would spend about three years in detention before any verdict.",
   "detention_corridor `door`, cut to `chair`; chapter super \"It wasn't enough\"", "Fluorescent hum; the institutional tick")
vo(c, "c05_coop", "She cooperated, he wrote. She answered all their questions, and handed over the emails the organizers had sent her.",
   "detention_corridor `chair`, cut to evidence_table `page`: S1 p. 2, \"cooperated with the authorities, answered all their questions, produced the emails she received from the organizers\" lit (the emails of chapter 01, paid on screen)",
   "Paper", arch="S1 p. 2 l.48-50")
hold(c, "c05_enough", 2.2, "(silence)", "the marker reaches \"but unfortunately it wasn't enough\": a tight crop on those words, held", "Paper, then the tick alone")
hold(c, "c05_drop", 1.0, "(silence)", "void_stage `pool`: the empty circle of light", "Room tone falls away to -40 LUFS: a sound drop")
vo(c, "c05_assault", "In 2024, Tim also told the commission that Dawn had told their father she was sexually assaulted in the detention facility. That has not been independently established. We won't recreate it.",
   "void_stage `pool`, slow push; nothing of any event, no figure in the light", "Room tone only: no score, no effect")
hold(c, "c05_wait", 3.0, "(no voice)", "the calendar (built, gfx/type.html `calendar`): 2014, 2015, 2016, 2017 in the dark beside the pool", "The institutional tick alone")
tim(c, "c05_warn", "I hope you can see that something like this could happen to a lot of people.",
    "S5 l.670-671", "REAL 2024 stream in sync: he looks up from his pages to the dais",
    "The hearing room", note="V01 est 52:50")
tim(c, "c05_found", "After her trial she was found guilty and received the—", "S5 l.675",
    "courtroom `wide`, locked. HOLD: \"received the\" alone in the story type",
    "The tick stops on the hold; 1.2 s of digital silence", note="V01 est 53:10", held=True)
hold(c, "c05_h4", 1.2, "(hold)", "courtroom `wide`, the held words", "Digital silence")

# ---------------------------------------------------------------- 06
c = "06"
tim(c, "c06_resume", "'death penalty with 2-year reprieve.'", "S5 l.675-676",
    "void_stage `dawn_close`: TYPE DEATH SENTENCE WITH TWO-YEAR REPRIEVE beside her; chapter super \"Found guilty\"",
    "One low impact")
tim(c, "c06_duped", "She was duped. She was scammed! She trusted the wrong people! She doesn't deserve this! My sister is trusting and believes that people are good.",
    "S5 l.676-678", "REAL 2024 stream in sync: the first time the viewer sees him angry. Held on him for the whole clip",
    "The hearing room, nothing added", note="V01 est 53:16", rate=140)
vo(c, "c06_words", "The words matter. It was a suspended death sentence, not an order for her immediate execution. It was later reduced to life in prison.",
   "void_stage `dawn_close`: on a cut, the type changes in place to LIFE IN PRISON; then courtroom `dock` (hands on the rail)", "Nothing at \"life\"")
vo(c, "c06_china", "China sees a serious crime. In 2026, its foreign ministry told Reuters that she and another American are serving sentences for serious drug-related crimes, handled according to the rule of law, with their health and rights protected.",
   "prison_exterior `wall`, cut to `tower`", "Rain on concrete",
   arch="None on screen: Reuters gives the ministry's words as a paraphrase, so nothing is typed as a quote")
vo(c, "c06_mule", "Her family insists she was what investigators call a blind mule: someone who carries drugs for traffickers without knowing it.",
   "baggage_belt `belt`", "Belt rollers")
vo(c, "c06_advice", "The State Department's advice is plain: never carry gifts or luggage across a border for people you don't truly know. Dawn thought she knew them. She'd spent weeks in their company.",
   "evidence_table `purses`, cut on \"Dawn thought\" to hongkong_street `company`, the two men from behind")
vo(c, "c06_judge", "According to her family, and to reporting on the court's reasoning, the judge recognised that she had been deceived, and concluded that she should have known anyway.",
   "courtroom `bench`, cut to evidence_table `folder`, closed (its second and last use)", "The score thins to one held note")
vo(c, "c06_dec", "Deceived.", "void_stage `dawn_close`, locked")
hold(c, "c06_beat", 0.6, "(beat)", "the same")
vo(c, "c06_guilty", "And guilty anyway.", "the same", "Then silence", gap=0)
hold(c, "c06_sil", 2.0, "(silence)", "the same, locked", "Total silence")
vo(c, "c06_pull", "In June 2024, her brother was let in to see her.", "prison_exterior `tower`", "Rain, wind", gap=1.5)

# ---------------------------------------------------------------- 07
c = "07"
vo(c, "c07_prison", "Guangdong Women's Prison. It had taken him six to eight months to get permission.",
   "prison_exterior `gate`; chapter super \"Locked up as well\"", "Rain on concrete")
vo(c, "c07_glass", "He found a sister who had lost weight, and was very pale.",
   "visiting_room `wide`, cut to `glass` (the long-sleeved uniform)", "The line's hiss; the institutional tick")
vo(c, "c07_health", "Prison doctors had found uterine fibroids, and possibly ovarian cancer: a possibility, not a diagnosis. After heavy bleeding and many blood transfusions, she was advised to have a hysterectomy. She refused, out of distrust.",
   "void_stage `cell_floor`, cut to `cell_dawn` (seated, three-quarter back, small)", "A low pulse, very slow")
vo(c, "c07_work", "She still had to work, making lithium batteries.", "void_stage `cell_far`, slow pull back")
tim(c, "c07_because", "After my visit to her, I updated my father on her condition. I had to leave out some details of her physical appearance because—",
    "S5 l.694-696", "home `dining_gene`: Gene alone at the head of the table in the cold blind light; never close on his face. HOLD: \"because\" alone in the story type",
    "The domestic tick; on the hold, 1.2 s of digital silence", note="V01 est 54:50", held=True)
hold(c, "c07_h5", 1.2, "(hold)", "home `dining_gene`, the held word", "Digital silence")
tim(c, "c07_91", "my dad is 91 and has recently been diagnosed with cancer. I wanted to avoid giving him an additional shock.",
    "S5 l.696-697", "home `dining_gene`, slow push", "The domestic tick")
tim(c, "c07_locked", "In a strange way, my dad is locked up as well. He is worried that with all this, he's not going to live long enough to see his daughter free and safe.",
    "S5 l.704-706", "home `chair_gene`: Gene in profile in the blind's stripes, locked", "The domestic tick",
    note="V01 est 55:06. The fear that the chapter 08 date pays")
tim(c, "c07_letter", "And she said, and I'm going to quote this to bring some of her own words to this hearing: 'I, Dawn Michelle, refuse to take the surgery and will hold China liable for all the consequences from August 11, 2021, in regard to my tumor and safety of my life.'",
    "S5 l.718-722", "REAL 2024 stream in sync up to the colon; then void_stage `pool`, the empty light, with her words typed line by line on the dark beside it, in sync with his reading (the only words of hers set in type in the film)",
    "His voice only", note="V01 est 55:58. Stop before l.723", rate=135)
tim(c, "c07_home", "Gentlemen, this isn't political for me and my family. I'm just asking you, as a brother, just bring my sister home. Do whatever it takes; just bring her home.",
    "S5 l.732-734", "REAL 2024 stream in sync: the tearful close of his statement", "The hearing room",
    note="V01 est 57:06. Stop before \"Thank you.\"", rate=130)
hold(c, "c07_after", 1.0, "(silence)", "the same, held on him after the last word", "The room only: a sound drop")
vo(c, "c07_senator", "Later, a senator asked him about that visit. Armed guards with long guns had escorted him, he said. They took his passport.",
   "REAL 2024 stream, the question period (the senator at the dais, then Tim listening); cut to prison_exterior `gate`", "Rain, far")
tim(c, "c07_advis", "After this hearing I don't believe it would be advisable for me to go and visit my sister again.",
    "S5 l.1273-1274", "REAL 2024 stream in sync", "The hearing room; then 1.5 s of room tone", note="V01 est 1:40:02", gap=1.5)

# ---------------------------------------------------------------- 08
c = "08"
vo(c, "c08_journey", "Their father had made that journey too.", "aircraft_cabin `window`; chapter super \"Not on the flight\"", "Engine hum, far")
tim(c, "c08_missed", "When my father went to visit my sister, he actually missed his flight home. And when I went to pick him up, he wasn't on the flight, and I thought he was detained as well.",
    "S5 l.1056-1058", "REAL 2024 stream in sync for 2 s (the question period); then baggage_belt `arrivals` (NEW layout): the reclaim belt running empty at night, Tim's statue waiting at its end",
    "Belt rollers; on \"detained\", the belt motor stops", note="V01 est 1:25:19")
hold(c, "c08_sil", 1.0, "(silence)", "baggage_belt `arrivals`, the belt stopped", "Silence")
vo(c, "c08_home", "One call to the State Department found him. He had only missed his flight.",
   "aircraft_cabin `window`", "Engine hum")
vo(c, "c08_that", "That time, he came home.", "home `chair_gene`: Gene in profile", "The domestic tick")
vo(c, "c08_life", "Gene Hunt had served in the Army, worked as a skimmer in the steel mills, and driven a Chicago bus, before thirty-two years in the police.",
   "the family's photograph of Gene (if they grant it), still, a 1 % drift; fallback home `dining_gene`", "The domestic tick",
   arch="Gene's photograph from the family (P07 memorial image or another they choose), with permission; never the Tribune portrait without a licence")
vo(c, "c08_fire", "As a boy, Tim watched him save the next-door neighbours from a house fire, and followed him into the police.",
   "evidence_table `page`: S1 p. 2 l.68-70 lit (\"I once witnessed him save our next-door neighbors when their house caught fire\"); the foot of the page, with his phone number and e-mail, never in frame",
   "Paper", arch="S1 p. 2 l.68-70")
vo(c, "c08_one", "There was one person he could not bring home.", "void_stage `dawn_high`, small in the beam")
vo(c, "c08_campaign", "In May 2025, Tim says, the United States formally asked for her release on humanitarian grounds. That September, a bipartisan bill was introduced in Congress, named for her and for Nelson Wells Junior, another American held in China.",
   "tim_desk `letters`, TYPE MAY 2025 on the dark; cut to evidence_table `page` with the bill's first page, both names lit as printed (fallback: the S7 release)", "Pen on paper",
   arch="H.R. 5491 first page (U.S. government work) or the S7 release")
vo(c, "c08_none", "None of it brought her home.", "detention_corridor `door`", "Fluorescent hum")
vo(c, "c08_died", "On January 25th, 2026, four hundred and ninety-four days after that first hearing, Gene Hunt died. He was ninety-two.",
   "home `dining_gene`, cut to `chair_gene`; on \"died\", a straight cut to the same frame empty, home `chair` (registered within 0.001 px). TYPE: JANUARY 25, 2026 on the dark wall",
   "The domestic tick stops dead on \"died\"", gap=0)
hold(c, "c08_total", 2.0, "(silence)", "home `chair`, empty, locked", "Total silence: no score, no room tone")
vo(c, "c08_never", "He never saw Dawn come home.", "straight cut to void_stage `chair`, the same chair alone in its pool, matched", "Silence", gap=0)
hold(c, "c08_after", 3.0, "(silence)", "void_stage `chair`, push 3 %", "Room tone returns; then, faint, the institutional tick: her clock never stopped")
vo(c, "c08_pull", "Six months later, though he had told the commission it wouldn't be advisable, Tim went back.",
   "void_stage `chair`, held", "The tick", gap=1.2)

# ---------------------------------------------------------------- 09
c = "09"
hold(c, "c09_gate", 1.5, "(no voice)", "prison_exterior `gate`; TYPE: JULY 2026; chapter super \"When?\"", "Rain")
vo(c, "c09_again", "In September, he sat before the commission again.", "REAL 2026 stream, the wide of the room; TYPE: SEPTEMBER 2026", "A large quiet room")
vo(c, "c09_books", "Some things had improved, he told them. More visits. A few books.", "REAL 2026 stream, Tim at the table", "The hearing room", arch="S2 l.20-26, paraphrased")
tim(c, "c09_recog", "I visited her in July of this year. And I did not recognize the sister I saw.",
    "S2 l.34-36", "REAL 2026 stream in sync", "The hearing room", year=2026, note="V03 +0.9-1.1 min. Spoken per the Epoch Times (catalogue A16). GATE G2")
vo(c, "c09_desc", "She had aged dramatically, he said. Slumped over. Frail. Her teeth had yellowed and shifted. Her hair was much greyer. She struggled to stay focused.",
   "visiting_room `reverse`: over Dawn's shoulder (long sleeves) through the glass to Tim, the handset at his ear; never her face", "The line's hiss; the institutional tick",
   arch="S2 l.40-56, paraphrased in the narrator's voice")
vo(c, "c09_spared", "Two years earlier, he had spared his father some of the details. Now there was no father to spare.",
   "REAL 2026 stream, muted under the voice: the two-shot in which Nelson Wells Sr. puts his arm around Tim (from the passage about his father later in the same statement); if the frame is not usable, home `dining`, the empty table",
   "Room tone of the hearing", arch="V03 two-shot (catalogue A16, V06)")
vo(c, "c09_back", "But there was one thing she kept coming back to.", "visiting_room `glass`, locked")
tim(c, "c09_when", "And she keeps asking me the same question. 'When?' She wants a date. A date when she will be released. And I have to tell her: 'I don't know.' 'I don't have a date.' 'I can't give you a date.'",
    "S2 l.62-72", "Straight cut to the cold open's frozen frame, registered exactly. It moves: the held sentence plays again from its first word and runs on, in sync",
    "The hearing room", year=2026, note="V03 +1.7-2.0 min. GATE G1. Fallback in the gate", rate=115)
hold(c, "c09_clock", 3.0, "(silence)", "visiting_room `clock` (NEW camera on the existing prop): no numerals, the second hand moving (a black overlay, never red)", "The institutional tick alone")
tim(c, "c09_false", "And when I tell her that, she becomes angry. She tells me that all of this has done is 'fill her head with false hopes.'",
    "S2 l.74-76", "REAL 2026 stream in sync", "The hearing room", year=2026, note="V03. GATE G2")
hold(c, "c09_empty", 2.0, "(silence)", "visiting_room `empty`: the handset on its hook", "Silence but the tick")
vo(c, "c09_asked", "Twelve years ago, in a room at an airport, officers asked Dawn a question. She answered it.",
   "inspection_room `match`; YES lands in its cold-open place on \"answered it\"", "The opening drone returns, quiet")
vo(c, "c09_now", "Now she's the one asking. And no one can give her a date.",
   "straight match cut on the bags to void_stage `bags`; YES erodes and WHEN? rises in its place (the built `yes_when` piece)", "", gap=1.0)
vo(c, "c09_every", "Her yes. Her letter. Her question. Every word of Dawn's in this film has reached you the same way: through her brother.",
   "void_stage `dawn`, small in the beam")
vo(c, "c09_status", "As of November 2026, Dawn Michelle Hunt is still in prison in China. Her family is still asking for her release on humanitarian grounds.",
   "the real photograph returns: P03, full frame, still (at most a 1 % drift), the only real face of Dawn in the film, seen twice", "Silence but the tick",
   arch="P03 (second and last use)")
tim(c, "c09_father", "My father did not get to see his daughter come home. I am asking you to help make sure that I do. And, more importantly, that Dawn does.",
    "S2 l.226-228", "REAL 2026 stream; on \"I am asking you to help make sure that I do\", a straight cut from his hands on his papers to the same hands on the family table: home `tim_head` (NEW layout), Tim's statue in Gene's seat, two chairs empty, registered to the `dining_gene` frame; back to the real stream for \"And, more importantly, that Dawn does.\"",
    "The hearing room; under the home shot, the domestic room with no tick", year=2026, note="V03, near the end of his statement. GATE G2", gap=1.0)
tim(c, "c09_thanks", "Thank you for hearing me.", "S2 l.230",
    "REAL 2026 stream in sync; a straight cut on his last word to void_stage `bags`, WHEN? held",
    "", year=2026, note="V03. GATE G1: if he ended on other words, end on those", gap=0)
hold(c, "c09_end", 5.0, "(no voice after his)", "void_stage `bags`, WHEN? held; the end screen sits in YouTube's end-screen area beside the bags, never over them",
     "The opening drone resolves on one warm piano note; 2 s of silence at the very end")
