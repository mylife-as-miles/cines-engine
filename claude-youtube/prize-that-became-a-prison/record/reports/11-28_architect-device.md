# architect:device

*Helper report, 2026-11-28 05:19 UTC*

**title:** The Prize That Became a Prison: V3 architecture, "The Held Sentence"

## logline

In 2014 a woman from a family of Chicago police officers said "yes" when Chinese airport officers asked whether two bags were hers. Twelve years later her words reach the world only through her brother, who tells Congress the one question she keeps asking him and admits that he cannot answer it.

## device

THE HELD SENTENCE. The film is built inside Tim Hunt's real testimony. His recorded voice from the two CECC hearings is the spine: 18 Sep 2024 (oral statement S5 l.636-734, answers from l.1054) and 22 Sep 2026 (S2). The chapters hinge on his sentences. At a hinge his voice stops mid-sentence, on the word just before the next part of the story. On real footage the frame freezes on his face. Over a statue plate, his last few words stay alone in the cinema-serif story type. Either way there is 1.0-1.2 s of digital silence, not room tone. The narrator and the reconstruction then open up what the sentence was about to say, and his voice comes back on the next syllable to finish it. One sentence is held for the whole film. The cold open ends on his 2026 voice, "And she keeps asking me the same question.", frozen. It is finished at about 11:47 from the same frame: "'When?' She wants a date... 'I can't give you a date.'" The film ends when his testimony ends: "Thank you for hearing me."

Three rules keep it honest and readable without labels:
1. Order. Within each hearing, his statement plays in the order he spoke it. Sentences may be skipped, but never moved and never spliced inside. Answers from the question period are placed whole, with one clause-boundary trim that is logged. Only the cold open and its teaser flash forward.
2. Picture grammar. Where a camera was (the two hearings, published photographs, published pages), the viewer sees the real thing. Where no camera was (Chicago, Hong Kong, the airport room, detention, the prison, the dining room, the arrivals hall), the viewer sees statues. The statue of Tim at the hearing_room witness table is retired, because the real man replaces him. The viewer learns this grammar by 1:30 without being told.
3. Dawn is heard only as he reported her: her "yes", her handwritten letter, her "When?", her "false hopes". The film says so at the end.

Why it holds a thumb-flick viewer:
- An unfinished sentence in a real man's voice is an itch, and the viewer stays to hear him finish it. There are six holds, all in the first half, where curiosity drives the film. The second half lets whole sentences land, where weight drives it.
- It creates dramatic irony. His 2024 voice already knows the ending while the 2014 statues walk toward it, so each "she agreed" in his voice is a step toward the room the cold open has already shown.
- Every return of his voice proves again that this is someone's brother and not a story.
- The attribution the facts demand ("according to her brother") stops being a hedge and becomes the form.
- The ending is neither a moral nor a triumph: he simply stops talking.

Why it beats the other candidates:
- The luggage's story ends in 2014.
- A count of days needs an arrest date that no source gives.
- A fee receipt needs an amount that no source gives, and it imitates a real record.
- Telling it in reverse kills the forward pull and ends on the happiest day of the case.
- "Yes" on its own is version 2's motif. It survives here as the first word of hers that he quotes, and YES / WHEN? stays as the end image.
- I know of no true-crime YouTube film that uses a family's public testimony as its clock, with one real sentence held open for eleven minutes. Tape-commentary channels annotate interrogation footage as their subject; fern and LEMMiNO insert archive as illustration.

Buildable: the official CECC streams are U.S. government work. The rest is word timings from forced alignment, a freeze-frame, one type state, and an archival-audio track in cut.json.

## first_60s

24 fps. VO = the narrator (present tense, close, about 165 wpm). TIM = Tim Hunt's real recorded voice. Every join is a straight cut; no fades, no black.

0:00.0 PICTURE: checkin_hall `scale` piece (built). The display's bar fills and OVERWEIGHT lands at 0:01.25 with its own glow. SOUND: belt motor, terminal room tone at about -32 LUFS, one soft beep at 0:01.25. No music.
0:00.8-0:02.0 VO: "The bags are overweight."
0:02.3-0:04.1 VO: "Only slightly. There's a small fee."
0:04.0 CUT to checkin_hall `shoulder`: her hand slides the booklet across the desk (push 4 %). SOUND: paper on laminate.
0:04.3-0:05.1 VO: "She pays it."
0:05.4 CUT to checkin_hall `wide`. TYPE: 2014 / CHINA rises low left on the dark wall at 0:05.6 (28-frame fade, 22-frame rise). SOUND: a far tannoy.
0:05.6-0:10.0 VO: "Dawn Michelle Hunt, from Chicago, is on a trip she thinks she's won."
0:08.2 CUT to checkin_hall `profile`.
0:10.3 CUT to aircraft_cabin `window`.
0:10.3-0:16.8 VO: "Her brother says the people behind the prize sent her plane ticket. They even bought her that second bag." (S1 l.18-19 and l.30-31)
0:13.6 CUT to hotel_room `overhead`: her case and the duffel side by side on the bed.
0:17.0 CUT back to the scale display, tighter (the 0:00 piece from 2.0 s, OVERWEIGHT lit).
0:17.0-0:18.6 VO: "This, she pays for herself." (S1 l.36-37)
0:18.8 CUT to departure_gate `seated_called`: her head lifts. SOUND: the tannoy closer, words indistinct; a low pulse starts at about 70 bpm.
0:18.9-0:20.7 VO: "Then airport security calls her aside."
0:20.8 CUT to inspection_room `enter`. SOUND: a steel door.
0:21.0-0:23.4 VO: "Her brother told Congress what happened next."
0:23.5 CUT to inspection_room `wide_pre`: two closed bags on the steel, the officers, Dawn.
0:23.6-0:27.3 TIM (CECC hearing, 18 Sep 2024, oral statement, S5 l.665-666): "They escorted her to a room and her luggage was in the room as well." SOUND: his voice cleaned, with its room kept; the pulse ducks to -30 LUFS under him. No picture of him yet: no camera was in that room.
0:27.4 CUT to inspection_room `two_shot_pre`.
0:27.5-0:31.4 TIM (S5 l.667-668): "She was asked if the luggage belonged to her, to which she responded 'yes.'"
0:29.6 CUT to inspection_room `dawn_close`: calm, her hand on the case handle.
0:31.0 CUT to inspection_room `match`: the two bags, frontal. TYPE: YES lands over the dark wall above the bags on his "yes". SOUND: the pulse stops dead on the word.
0:31.4-0:32.4 Silence (room tone only, -38 LUFS). YES held.
0:32.4-0:38.8 TIM (S5 l.667-669, same breath): "She stated that she was asked multiple times, and each time she stated 'yes,' not knowing drugs were in the lining of the purses."
0:35.5 On his second "yes", YES again, harder, the frame tighter (the `yes` piece from 3.0 s).
0:36.0 CUT to inspection_room `handbags`: the three bags closed under the troffer.
0:37.6 On "lining", CUT to the red trace along one seam for 1.0 s (the `flash` piece); it leaves with the cut. This is the film's first red.
0:38.6 CUT to evidence_table `seam`, slow push. SOUND: a dry, close zip; a low drone rises from nothing.
0:39.0-0:41.4 VO: "Sewn into the linings: methamphetamine, authorities say." (no quantity in the cold open, because it is disputed; see chapter 4)
0:41.6 CUT to void_stage `dawn`: long-sleeved uniform, alone in the beam.
0:41.6-0:44.6 VO: "Her family says she had no idea it was there."
0:44.8 CUT to hotel_room `overhead_pre`: the three gifts on the bedspread.
0:44.8-0:47.4 VO: "She thought the handbags were a prize."
0:47.6 CUT to inspection_room `match`.
0:47.8-0:49.0 VO: "The luggage was hers."
0:48.6 Straight match cut on the two bags, registered to the pixel, to void_stage `bags`: the room vanishes around them.
0:49.3-0:51.0 VO: "The drugs, she said, were not." SOUND: drone and pulse cut dead on "not".
0:51.0-0:52.5 Silence (-40 LUFS).
0:52.5 CUT to courtroom `wide`, locked.
0:52.7-0:56.4 VO: "Three years later, a court sentences her to death, with a two-year reprieve."
0:54.3 CUT to void_stage `dawn_high`. TYPE: DEATH SENTENCE / 2017 in the dark beside the pool. SOUND: one low, plain impact on "death".
0:56.7-0:58.1 VO: "Today, she is serving life."
0:58.3 CUT to prison_exterior `tower`. SOUND: rain, wind.
0:58.5-1:01.9 VO: "In September 2026, her brother went back to Congress, and said this."

Continuation, 1:02-1:21:
1:02.1 CUT to the real 2026 hearing footage: Tim at the witness table, medium close, in sync. This is the first sight of the real man.
1:02.2-1:04.6 TIM (CECC hearing, 22 Sep 2026, S2 l.62; confirm against the video): "And she keeps asking me the same question."
1:04.6 FREEZE on his face at a natural rest (mouth closed), with 1.0 s of digital silence. This is the film's signature, and it opens the whole film's loop.
1:05.6-1:15.6 The teaser: six held shots at their own pace (1.4-1.8 s each, not cut to the beat). The music enters from nothing under the freeze and rises slowly. The shots: leather_market `purchase`; the real 2024 footage of Tim, TIM (S5 l.676): "She was duped."; courtroom `dock`; baggage_belt `arrivals` (new), TIM (S5 l.1058): "and I thought he was detained as well."; visiting_room `glass`, TIM (S2 l.36): "And I did not recognize the sister I saw."; home `chair_gene`.
1:15.6 TITLE: THE PRIZE THAT BECAME A PRISON over void_stage `bags` at the music's height, then 4 s of decay to silence.
1:20.6 Cut on the silence to chapter 1, which opens on the same voice in 2024.

## retention_map

Loops, by number:
- L0: "the same question" (1:04, paid at 11:47).
- L1: why the fee matters (0:05, paid at 4:40).
- L2: how a careful family's daughter ends up here (0:41, paid across 1:21-5:05).
- L3: what did the email promise (2:20, paid at 2:40).
- L5: the word "Australia" (3:40, deliberately left open at 5:50).
- L7: a death sentence for a prize? (0:54, paid at 8:15).
- L8: "I thought he was detained as well", who? (1:09, paid at 9:58).
- L10: "not advisable for me to go and visit my sister again" (9:40, paid at 11:05).
- L11: the father's clock (9:03, paid at 10:52).

0:00-1:00
- Opens L1 at 0:05 ("She pays it"), sharpened at 0:17 ("This, she pays for herself"). Pays the answer at 0:31 (yes) and the contents at 0:38. Opens L2 at 0:44 and L7 at 0:54.
- Re-hooks: 0:00 OVERWEIGHT; 0:10-0:17 the contrast (they paid for everything, she pays this); 0:21 the promise of the real record; 0:23 the first real voice; 0:31 YES and a sound drop; 0:37 the red seam; 0:47 "The luggage was hers. The drugs, she said, were not."; 0:54 the impact.
- Interrupts: a real voice over statues; 1 s of silence; 1 s of red; 1.5 s of silence.
- Exit risk: 0:00-0:10, an ordinary check-in. What stops them: the title and thumbnail have promised a death sentence, so the check-in plays as dread; the contrast line makes the fee strange; at 0:21 a real witness is promised.

1:00-2:00
- Opens L0 at 1:04 (the freeze) and plants L8 at 1:09.
- Re-hooks: 1:02 the first sight of the real man; 1:04 the freeze (the device is shown once, plainly); 1:16 the title; 1:21 the frozen voice comes straight back ("It all started when my sister was tricked..."); 1:27 the real published photograph of Dawn under the lamp (her face, not the statue's).
- Exit risk: 1:16-1:25, the classic drop after the title. What stops them: no gap; the first sound after the title is the voice they just heard cut off, and the real face lands 6 s later.

2:00-3:00
- Opens and pays L3 inside 25 s: on the page he filed, the prize is cash (S1 l.16); in his voice, it is an all-expenses-paid trip (S5 l.648-649). Plants the emails, which are paid at 6:35.
- Re-hooks: 2:00 a family of Chicago police officers (mother, father, three uncles); 2:20 the film checks its own witness on screen; 2:50 "The first part of the promise was true."
- Interrupts: the evidence_table `pair` with his spoken words typing beside the filed page; the real Hong Kong photograph at 2:55.
- Exit risk: 2:00-2:20, background without action (the references' sag). What stops them: each fact becomes a weapon later (a police family, a trusting sister), and the discrepancy gives the viewer something to investigate.

3:00-4:00
- Held "started to trust—" at 3:03, resumed at 3:06. "She agreed" in his voice at 3:15. Opens L5 with "Once again, she agreed" at 3:40. Held "she also won—" at 4:02.
- Re-hooks: the first hold inside the story teaches the rule (his sentences hinge the chapters); the narrator says the irony aloud at 3:48: "every one took her a step closer to that room."
- Interrupts: the route map drawing; the train; two freezes.
- Exit risk: 3:20-3:45, a travelogue. What stops them: dramatic irony (each yes walks her toward the room they have seen) and the hold at 4:02.

4:00-5:00
- Pays the hold with "some designer purses" at 4:06. Pays L1 at 4:30 and 4:40: the cold open's first shot returns, then the S1 line is lit and the marker stops on one word, "even". Held "waiting to board her—" at 5:00.
- Re-hooks: recognition of the scale shot; a close reading of one word; 4:50 the only full red in the film (the seam traced, the cut-away opening, a click).
- Exit risk: low; a plant pays and a hold is waiting.

5:00-6:00
- Resumes on "Australia flight" at 5:03. The room again in present tense, with his own "yes" twice (5:12, 5:17), a hard stop at 5:20, the split frame "two meanings" at 5:25.
- L5 comes back as a clue at 5:45: "One word in his account doesn't fit. It's the word his sentence stopped just short of." At 5:50 his footnote is lit: "I don't know the reason for this discrepancy." It stays open by design.
- Exit risk: 5:25-5:40, just after the first peak. What stops them: a discrepancy the device itself surfaced, and the brother admitting he cannot explain it.

6:00-7:00
- "The case was only beginning" at 6:12. The emails pay at 6:35 (S1 page 2 lit, held in silence on "it wasn't enough"). The allegation at 6:45: one attributed line over the empty pool of light, after a sound drop. The calendar runs from 2014 to 2017 at 6:55.
- Exit risk: 6:15-6:35, abstract detention. What stops them: the callback to the emails, and the hold at 7:08.

7:00-8:00
- Held "received the—" at 7:08, resumed at 7:11 in real synchronised footage. This is the first time the viewer sees him angry: "She was duped. She was scammed! She trusted the wrong people! She doesn't deserve this!" L7 starts to close.
- Re-hooks: his anger; at 7:30 DEATH SENTENCE WITH TWO-YEAR REPRIEVE changes in place to LIFE IN PRISON; at 7:40 China's side on the real Reuters page; at 7:55 "Dawn thought she knew them."
- Exit risk: 7:35-7:50, the official position. What stops them: 12 s on a real document, then straight back to the family.

8:00-9:00
- L7 pays at 8:15: "Deceived. And guilty anyway." followed by 2 s of silence. Chapter 7 begins: June 2024, six to eight months to get permission; at 8:40 health ("a possibility, not a diagnosis"); at 8:52 "Making lithium batteries."
- Exit risk: 8:25-8:50, clinical detail. What stops them: it is held to 25 s and lands on one concrete image; the next hold is ten seconds away.

9:00-10:00
- Held "because—" at 9:00, then "my dad is 91 and has recently been diagnosed with cancer...", which opens L11. At 9:10, "In a strange way, my dad is locked up as well." At 9:15, Dawn's own words for the first time, read by Tim on real footage (her letter). At 9:30, "just bring my sister home." At 9:38 the guards and the passport, then "not advisable... to go and visit my sister again", which opens L10.
- Chapter 8 begins at 9:46 with the father's missed flight, and L8 pays at 9:58.
- Densest real-voice stretch; low risk.

10:00-11:00
- 10:05: the State Department's office for Americans abroad found him. 10:15 Gene's working life. 10:28-10:43 the campaign (May 2025 request, September 2025 bill), held to 15 s on a real page between two father beats. 10:45 "None of them brought her home." 10:52 January 25, 2026, which pays L11, then 2 s of total silence. 10:57 "He never saw Dawn come home." then 3 s.
- Exit risk: after the death, viewers sense the end. What stops them: L0 (the question is still unheard) and L10 (he said he shouldn't go back) are both still open.

11:00-12:00
- 11:05 "That July, Tim went back to the prison anyway." pays L10. At 11:14, real 2026 footage: "And I did not recognize the sister I saw." The teaser fragment is now paid in full. 11:21-11:41 his description, in the narrator's voice over the visiting room seen through glass. 11:42 "one thing she kept coming back to." 11:46 the cold open's frozen frame returns; the viewer recognises it.
- Exit risk: 11:21-11:41, a list. What stops them: the frozen frame is about to move.

12:00-13:20
- L0 pays at about 11:47-12:02: "When?" and his three answers. 12:02 "fill her head with false hopes." Then 2 s of silence. 12:10 YES is back in its cold-open place; at 12:20 it erodes and WHEN? rises. At 12:27 a second reveal: every word of hers in the film reached us through her brother. 12:38 the real photograph returns with the November 2026 status. 12:51 his plea. 13:01 "Thank you for hearing me." 13:03 the bags and WHEN?, 2 s of silence, the end screen.
- Exit risk: 12:08, just after the payoff. What stops them: a bigger and truer reveal, her real face, and his last five words.

## chapters

The chapter titles are his own words, set as small supers on each chapter's establishing shot.

00 · The same question (0:00-1:21, 81 s)
- Shown in full above: the fee, the room, his real "yes", the seam, "The luggage was hers. The drugs, she said, were not.", the sentence, then the 2026 freeze, the teaser and the title.
- LAST LINE: TIM (2026): "And she keeps asking me the same question." [freeze]

01 · It all started (1:21-3:05, 104 s)
- TIM (2024, in sync for 2 s, then over Chicago): "It all started when my sister was tricked into believing she had won a contest." (S5 l.647-648)
- The real published photograph of Dawn under the evidence-table lamp. VO: "Before China, there was Chicago." Who she was: daughter, sister, former flight attendant, an artist who loved fashion and travel; intelligent and trusting; she entered sweepstakes with their mother, Tim told Reuters; a receptionist in 2014.
- The police family over home `dining_family`: Gene served 32 years and retired a sergeant, Tim served 28 (S1 l.67-70), and their mother and three uncles were officers too, the commission was told (S5 l.412-414). VO: "A family that knew what danger looked like."
- The inbox. Then the check on his own account, on evidence_table `pair`: the filed page with "she had won a cash prize" lit on the left; on the right, his spoken words type as he says them: "She received an email stating that she had won an all-expenses-paid trip to Hong Kong. She didn't believe it at first, but checked on the company and believed they were legitimate." (S5 l.648-651). VO: "In the statement he filed, the prize is cash. Out loud, it's a trip. Every version has the same shape: an unexpected win, and people ready to fly her across the world."
- Passport details; the ticket. VO: "The first part of the promise was true."
- Over the real Hong Kong photograph: TIM (S5 l.652-654).
- LAST LINE: TIM: "She went sightseeing, shopping, and started to trust—" [held]

02 · Once again, she agreed (3:05-4:05, 60 s)
- TIM resumes over hongkong_street `company`: "the organizers who put together her trip."
- TIM (S5 l.655-657): "...she was asked if she wanted to visit mainland China. After her positive experience in Hong Kong, she agreed."
- The visa and about nine more days (S1), drawn on the route map.
- VO: "The email became a ticket. The ticket became a city. And the city became a relationship..."
- TIM (S5 l.659-660): "The organizers then asked if she wanted to visit Australia. Once again, she agreed." The Australia line is dashed and never turns solid.
- VO: "Every answer she gave them was reasonable. And every one took her a step closer to that room."
- LAST LINE: TIM (S5 l.660-661): "Before she left for her Australia trip, she was told that she also won—" [held, on evidence_table `purses`]

03 · Some designer purses (4:05-5:05, 60 s)
- TIM resumes over hotel_room `accept`: "some designer purses. Trusting the organizers, she took the purses and packed them in luggage given to her by the organizers."
- VO, from his written statement: her luggage was full; the Baiyun Leather Market; the organizers bought an extra bag. Two pieces of luggage, both checked in her name.
- The scale: OVERWEIGHT. "She paid the fee."
- The S1 line is lit: "She told me that she even paid a small excess weight fee." VO, after a beat: "Even."
- The seam traced in red, in full; the cut-away opens and closes.
- LAST LINE: TIM (S5 l.663-664), over baggage_belt `curtain`: "It was at the airport, waiting to board her—" [held]

04 · Yes (5:05-6:15, 70 s)
- TIM resumes: "Australia flight, that she was called by airport security."
- In present tense: the room; his "'yes'", then "They ask again.", then "'yes'" (the two quoted words from S5 l.668); a hard stop at the discovery; the split frame and "Two different meanings."
- VO on the quantity: "Reports differ slightly: two kilograms in some, about four and a half pounds in others. We haven't seen the court's own figure."
- VO: "One word in his account doesn't fit. It's the word his sentence stopped just short of." S1 footnote lit (l.45-46): "...a journalist said a court record says she was on her way to Qingdao... I don't know the reason for this discrepancy." VO: "Neither do we." Two dashed routes, neither solid.
- Arrested in 2014.
- LAST LINE: VO: "The trip ended in that room. The case was only beginning."

05 · It wasn't enough (6:15-7:10, 55 s)
- About three years of detention before any verdict.
- S1 page 2 lit: "answered all their questions, produced the emails... but unfortunately it wasn't enough." The emails from chapter 1 are paid, held in silence.
- The allegation in one sentence, over the empty pool of light: attributed to Tim's 2024 testimony, "not independently established. We won't recreate it."
- The calendar from 2014 to 2017.
- LAST LINE: TIM (S5 l.675): "After her trial she was found guilty and received the—" [held; the clock stops]

06 · Duped (7:10-8:25, 75 s)
- TIM resumes over the locked courtroom, then cuts to real footage in sync: "'death penalty with 2-year reprieve.' She was duped. She was scammed! She trusted the wrong people! She doesn't deserve this!"
- VO: "The words matter." It was a suspended death sentence, later reduced to life. The type changes in place.
- China's foreign ministry to Reuters, May 2026, in its quoted words only, on the real page.
- A blind mule. The State Department's warning (S9) moves here from the end: "Dawn thought she knew them. She had spent weeks in their company."
- The judge, attributed to the family and to reporting: deceived, and should have known.
- LAST LINE: VO: "Deceived. (beat) And guilty anyway." [2 s of silence]

07 · Locked up as well (8:25-9:45, 80 s)
- Guangdong Women's Prison. June 2024; six to eight months to get permission (S5 l.1077-1078).
- Weight loss and pallor; fibroids; ovarian cancer as a possibility, not a diagnosis; transfusions; the hysterectomy refused out of distrust. "Making lithium batteries." (S5 l.2004-2006)
- TIM (S5 l.694-697): "I had to leave out some details of her physical appearance because—" [held on home `dining_gene`] "my dad is 91 and has recently been diagnosed with cancer. I wanted to avoid giving him an additional shock."
- TIM (S5 l.704-705): "In a strange way, my dad is locked up as well."
- VO: "Then he read the commission something in his sister's own hand." TIM, on real footage (S5 l.718-722): "'I, Dawn Michelle, refuse to take the surgery and will hold China liable for all the consequences from August 11, 2021, in regard to my tumor and safety of my life.'"
- TIM (S5 l.733-734): "I'm just asking you, as a brother, just bring my sister home. Do whatever it takes; just bring her home."
- Later in the hearing, TIM (S5 l.1268-1274, one trim), over prison_exterior `escort`: armed guards with long guns; "They took my passport. They held my passport..."
- LAST LINE: TIM: "After this hearing I don't believe it would be advisable for me to go and visit my sister again."

08 · Not on the flight (9:45-11:05, 80 s)
- VO: "Their father had made that journey too."
- TIM (S5 l.1056-1061), over baggage_belt `arrivals` (new): "When my father went to visit my sister, he actually missed his flight home. And when I went to pick him up, he wasn't on the flight, and I thought he was detained as well." Then 1 s of silence, then "...the person at ACS, she located him..." VO: "He had missed his flight. He was on another one, on his way home."
- Gene: Army, a skimmer in the steel mills, a CTA bus driver, 32 years in the Chicago police (S2 l.120-126). VO: "There was one person he could not bring home."
- The May 2025 request (S2) and the September 2025 bill (S7). "None of them brought her home." "...running out of time."
- January 25, 2026: chair_gene cuts to the same chair empty; 2 s of total silence.
- LAST LINE: VO: "He never saw Dawn come home." [3 s; only room tone returns]

09 · When? (11:05-13:20, 135 s)
- Shown in detail under the ending.
- LAST LINE: TIM (S2 l.230): "Thank you for hearing me."

Total length: 13:20.

## archival

Tim's real voice comes in about 21 clips, about 2:45 in all (about 20 % of the film; the narrator carries about 70 %). Clips from the 2024 hearing come from the official CECC stream (YouTube sjlIGICRbOY). Clips from the 2026 hearing come from the official stream (t9DSmXBQB3Y), and every S2 line must be confirmed against what he actually said.

Audio in the cold open, 0:00-1:21
- 0:23 S5 l.665-666 "They escorted her to a room and her luggage was in the room as well." Over statues, because no camera was in that room; the hook's first real proof.
- 0:27 S5 l.667-668 "She was asked if the luggage belonged to her, to which she responded 'yes.'" Her word, in the only voice that carries it; YES lands on it.
- 0:32 S5 l.667-669 "...each time she stated 'yes,' not knowing drugs were in the lining of the purses." The reversal at 0:38, in the family's own words.
- 1:02 S2 l.62 "And she keeps asking me the same question." The real face, frozen: the loop that runs the whole film.
- Teaser, played as previews and heard in full later: S5 l.676 "She was duped."; S5 l.1058 "and I thought he was detained as well." (a loop: who?); S2 l.36 "And I did not recognize the sister I saw."

Audio in the body, 1:21-11:05
- 1:21 S5 l.647-648 "It all started when my sister was tricked into believing she had won a contest." The resumed voice bridges the title drop.
- 2:25 S5 l.648-651, the all-expenses-paid trip and "believed they were legitimate", set against S1 l.16 "cash prize" on the page: the film checks its own witness.
- 2:55 S5 l.652-654, held on "started to trust—".
- 3:15 S5 l.655-657 "...she agreed."
- 3:40 S5 l.659-660 "Once again, she agreed." The dramatic-irony ratchet.
- 4:02 S5 l.660-663, held on "she also won—".
- 5:00 S5 l.663-665, held on "waiting to board her—", then "Australia flight": the disputed word is placed so that the film must deal with it.
- 5:12 and 5:17 the two quoted "yes" words, S5 l.668.
- 7:08 S5 l.675-678, held on "received the—", then "She was duped. She was scammed!..." His anger, seen in sync.
- 9:00 S5 l.694-697, held on "because—": the son protecting the father; the hinge into the father's story.
- 9:10 S5 l.704-705 "In a strange way, my dad is locked up as well."
- 9:15 S5 l.718-722, Dawn's letter. Her own words, the first time she is heard, on real footage of him reading.
- 9:30 S5 l.733-734 "just bring my sister home."
- 9:38 S5 l.1268-1274, the guards, the passport, "not advisable": a threat in his own words that opens L10.
- 9:46 S5 l.1056-1061, the father's missed flight: the film's third airport and a real fear.

Audio in chapter 9
- S2 l.34-38 "I visited her in July of this year. And I did not recognize the sister I saw. Not the sister I remember from my visit in 2024."
- S2 l.62-72, "When?" and his three answers.
- S2 l.74-76 "fill her head with false hopes". It indicts even the hearing, which keeps the ending honest.
- S2 l.226-228 "My father did not get to see his daughter come home. I am asking you to help make sure that I do. And, more importantly, that Dawn does."
- S2 l.230 "Thank you for hearing me." The device ends when he stops.

Not used
- S5 l.1833 (the allegation in his voice): the narrator says it once instead, so it never becomes a set piece.
- S5 l.1850-1858 (her "no" under duress and "Now imagine..."): that exchange belongs to the allegation.
- S5 l.963-965 (Chair Smith on the NYT and the guards).
- S5 l.724-731 (Dawn's and Tim's claims of "innocent status" and Judge Zhang Hui Ting): unverified claims that would need a rebuttal the film cannot source.
- S2 l.84 ("She is 54"): her age does not add up.

Picture
- Real hearing footage only where he speaks in sync: 1:02, the 1:21 opening, 7:11, 9:15, 11:14, 11:47 and 12:51-13:03. It is short every time.
- The published photograph of Dawn, from the family site (S6) or press coverage (S3, S4), with permission or a logged fair-use reason. It appears twice: at 1:27 as a print on the evidence table under the lamp, so the statue becomes a person, and at 12:38, full frame and held still, under the status line. Never retouched, colourised or upscaled by a generative tool.
- A photograph of Gene, if the family published one, at 10:15 over his working life, before the statue takes over for his death.
- The 2024 visit's headphone listener (S5 l.1847-1849) is optional and off by default.

Documents (shown as paper, with no added credit)
- S1 page 1 states: "cash prize"; the fee line, with the marker stopping on "even"; footnote 1.
- S1 page 2: the emails and "it wasn't enough".
- The Reuters page of 11 May 2026 (S3): only the ministry's quoted words are lit.
- The S7 press release, or the bill's first page: both names lit, Dawn's and Nelson Wells Jr.'s.
- Optional: the New York Times article of 11 Sep 2024, which S5 cites (Humphrey's appendix), with its headline exactly as printed. Only if fetched and cleared.
- Press video (NBC Chicago S4, Reuters, RFA in MEDIA_CATALOGUE) is used only if a clip beats a reconstruction, in excerpts of 10 s or less, with chyrons and logos cropped out.

## ending

11:05-13:20. The device closes three ways: the held sentence finishes, the testimony ends, and the film stops when he stops.

11:05 prison_exterior `gate`, with JULY 2026 on the wall. VO: "That July, Tim went back to the prison anyway." This pays L10 from 9:38.

11:09 Real 2026 footage. VO: "In September, two years after his first testimony, he sat before the commission again." TIM (S2 l.34-38): "I visited her in July of this year. And I did not recognize the sister I saw. Not the sister I remember from my visit in 2024." (Version 2's "barely recognised" is corrected here.)

11:21 visiting_room `reverse`, over Dawn's shoulder through the glass to Tim. VO, from S2 l.40-56: she had aged dramatically; her posture was that of someone much older; her teeth had yellowed and shifted; her hair was much greyer than two years before; she struggled to stay focused. This is his description, never acted out on her face.

11:42 visiting_room `glass`, locked. VO: "But there was one thing she kept coming back to."

11:46 A straight cut to the cold open's frozen frame, the same frame registered exactly. It moves. TIM (S2 l.62-72): "And she keeps asking me the same question. 'When?' She wants a date. A date when she will be released. And I have to tell her: 'I don't know.' 'I don't have a date.' 'I can't give you a date.'"

12:02 TIM (S2 l.74-76): "And when I tell her that, she becomes angry. She tells me that all of this has done is 'fill her head with false hopes.'"

12:08 visiting_room `empty`, the handset on its hook. 2 s of silence.

12:10 inspection_room `match`, then a match cut on the bags to void_stage `bags`. VO: "Twelve years ago, in a room at an airport, officers asked Dawn a question. She answered it. Yes." YES sits in its cold-open place.

12:20 VO: "Now she's the one asking." YES erodes and WHEN? rises. VO: "And no one has an answer."

12:27 void_stage `dawn`, small in the beam. VO: "Her yes. Her letter. Her question. Every word of Dawn's in this film has reached you the same way: through her brother."

12:38 The real photograph of Dawn, full frame, still. VO: "As of November 2026, Dawn Michelle Hunt is still in prison in China. Her family is still asking for her release on humanitarian grounds."

12:51 Real 2026 footage. TIM (S2 l.226-228): "My father did not get to see his daughter come home. I am asking you to help make sure that I do. And, more importantly, that Dawn does."

13:01 TIM (S2 l.230): "Thank you for hearing me." A straight cut on his last word to void_stage `bags`, with WHEN? held and the opening drone returning quietly. It resolves on one warm piano note, then 2 s of silence and the end screen. The links sit in YouTube's end-screen area, never over the bags.

No narrator line comes after his. Nothing in it is triumphant. Version 2's twist ("a question no one in the room can answer... it was hers") was a narrator's trick. It is traded for two truer payoffs: a real man saying "I don't know" three times, and the realisation that we never heard her. The State Department's warning moves to chapter 6, so the ending carries no moral. Before upload, the publication gate re-checks her status.

## new_visuals

Existing plates and pieces carry about 80 % of the picture: checkin_hall, departure_gate, inspection_room, evidence_table (purses, seam, pair, page, passport, tickets), hotel_room, leather_market, baggage_belt, courtroom, detention_corridor, void_stage, prison_exterior, visiting_room, home (dining_family, dining_gene, chair_gene, chair), the route map, the calendar, YES / WHEN?, the type pieces and the document composite.

What needs building:
1. Archival acquisition and log. The author downloads the official CECC streams of 18 Sep 2024 (sjlIGICRbOY) and 22 Sep 2026 (t9DSmXBQB3Y), because YouTube blocks this server; the NTD feeds are alternate angles only. Log the timecode of every Tim clip and its rights in archive/MEDIA_CATALOGUE.md. Clean up the dialogue (de-noise, light de-reverb, keep the room) and match its loudness to the narrator. Conform the picture to grade A. Crop out every broadcaster graphic, chyron and logo, because they are labels. A nameplate on the desk is part of the room and may stay, but don't feature it.
2. Word timings for every clip by forced alignment (whisper word timestamps or aeneas), stored as JSON. They drive the cuts, the holds and the typing.
3. The hold. Over a statue plate, a new draw(t) piece, gfx/held.html: his last 2-4 spoken words stay alone in Cormorant Garamond, paper white, low on the plate's dark area, and leave on the resume. Never red, and never his name, a date or a source. On real footage, a dead freeze-frame instead: no push, chosen at a natural rest, mouth closed.
4. An archival-audio track in design/edit/cut.json and tools/assemble.py: source file, in and out points, hold and resume flags, and a check that refuses any cut inside a sentence unless it is a logged clause trim.
5. The cash-or-trip pair. Plate: evidence_table `pair`, with S1 page 1 on the left ("cash prize" lit) and his spoken words typing on the right, timed to his voice.
6. The real photograph of Dawn. Plate: evidence_table `page`, as a print under the lamp (1:27), and full frame (12:38). Gene's published photograph, if one exists, the same way.
7. A new layout, baggage_belt `arrivals`: a Chicago arrivals reclaim at night, the belt running empty, the Tim statue in Chicago clothes waiting at its end. Then the belt stops.
8. A new layout, prison_exterior `escort`: Tim from behind, between two armed guards with long guns, walking toward the gate. The guard figures are variants of the officer outfit with no insignia, and the gun prop is generic, with no identifiable model. Plus an insert on evidence_table `passport`: a hand taking it.
9. visiting_room `reverse` (already planned). Optional: visiting_room `listener`, a standing figure with a headset and notebook beside Dawn, for June 2024 only.
10. Retire the Tim statue in hearing_room (witness, hands, dais, wide). The real footage replaces it, and the set stays only as a fallback if the footage cannot be used.
11. Documents: S1 page 1 with "cash prize" lit; footnote 1 (already planned); the Reuters page (S3) with only the quoted words lit; the S7 page or the bill page with both names; optional, the NYT page of 11 Sep 2024.
12. Chapter supers with new strings, his words: It all started / Once again, she agreed / Some designer purses / Yes / It wasn't enough / Duped / Locked up as well / Not on the flight / When?
13. Rebuild the teaser: six held shots at their own pace, three real-voice fragments, and music that fades in from nothing and rises slowly to the title, not cut to the beat. (This follows the author's stored preference from another film; see fact_risks.)
14. Narration V3, written from these chapters, re-recorded as scratch and re-timed. About 1,470 narrator words at 165 to 128 words a minute, plus about 2:45 of Tim, makes about 13:20.

## fact_risks

1. S2 is Tim's WRITTEN testimony. Every S2 line used as audio must be confirmed word for word against the 22 Sep 2026 video before the cut is locked: "And she keeps asking me the same question", "When?", the three "I don't know" lines, "false hopes", the plea and "Thank you for hearing me". If he spoke differently, use only what he said. If the frame line was not spoken, the fallback is the S2 page with the line lit and read by the narrator (weaker).
2. Version 2 says Tim "barely recognised" his sister. S2 l.36 says "I did not recognize the sister I saw." Correct it. Version 2's "her teeth had changed" should be "yellowed and shifted".
3. Version 2 gives Tim a motive he never states ("Tim put that detail in his testimony for a reason. To him, it shows how ordinary..."). Neither S1 nor S5 gives a reason. Replace it with the reading of his word "even".
4. His spoken 2024 account differs from the written one:
   - spoken "all-expenses-paid trip" against written "cash prize";
   - spoken "luggage given to her by the organizers" against written "purchased an additional bag".
   The fee, the visa, the Baiyun market and the Qingdao footnote exist only in the written statement (S1 and the S5 appendix), so they appear on the page or say "he wrote", never in his voice.
5. Australia or Qingdao stays disputed. His voice says "Australia" three times. The same chapter must show footnote 1, and both routes stay dashed.
6. The drug quantity: two kilograms (2024 coverage) against about 4.5 lb (S8). Say both and that the court's figure is unseen. Give no number in the cold open, always say "authorities say", and give no street value.
7. Dawn's age does not add up. S1 gives her birth date as 12 June 1971 and says "53" in August 2024, which agrees; S2 says "She is 54" in September 2026, when she would be 55. State no age in 2026 and leave out the "start a family... She is 54" line.
8. Tim's retirement: Chair Smith says 2017 (S5 l.414), but Tim says "until my recent retirement" (S5 l.701-702). Use no year, and never set it beside the 2017 sentence.
9. Gene's trip to China and the missed flight (S5 l.1056) are undated. Don't date them or say how many visits there were. "He was on another one, on his way home" is all that S5 l.1060-1062 supports.
10. The allegation: one narrator sentence, attributed to Tim's 2024 testimony (S5 l.1833), "not independently established", never staged and never in his voice. Use nothing from S5 l.1850-1858 or l.963-965.
11. The headphone listener and the guards with the passport belong to the June 2024 visit (S5 l.1252, l.1268, l.1847). Keep them out of the July 2026 scenes. The six to eight months refers to arranging the 2024 visit.
12. "Congress" is shorthand for the CECC, a commission of members of Congress and executive officials. Say "the commission" at least once (chapter 7).
13. The cold open claims no "only": by his account the organizers sent the ticket and bought the extra bag (S1), and the trip was all-expenses-paid (S5). It does not claim the fee was the only thing she paid for, and it never implies the drugs made the bags overweight.
14. The court "knew she was deceived" claim comes from the family and from reporting; nobody has reviewed the court record. Attribute it. Humphrey's claim that the "judicial documents show a lack of... evidence" (S5 appendix) is an advocate's opinion; leave it out.
15. China's position: only the words Reuters quotes verbatim (S3, 11 May 2026).
16. The May 2025 request is Tim's account (S2 l.184), and he adds that there was "no follow-up request" to his knowledge. The bill (S7, 22 Sep 2025) was introduced, not passed.
17. Gene died on January 25, 2026, aged 92 (S6, S2). Never imply the imprisonment caused his death.
18. Ethics of editing his voice: no cuts inside a sentence except the logged clause trim in S5 l.1271 (the Mr. Li clause), with the meaning kept. The two isolated quoted "yes" words in chapter 4 must always sit where they plainly read as her answer as he reported it. Teaser fragments are previews and must each play in full later. Freeze-frames are chosen for dignity.
19. Rights:
   - CECC footage is U.S. government work; prefer it to the NTD feeds.
   - Expect Content ID claims and keep the timecodes ready.
   - Press clips: excerpts of 10 s or less, logged, with their logos cropped.
   - Family photographs: permission, or a written fair-use reason.
   - Credits go only in the description; the PDF's S1 link returns 404 and needs correcting.
20. "Before China, there was Chicago" over the real photograph needs a photo the family presents as taken before 2014.
21. Re-check her status before upload, and never predict a release.

Memory used: the teaser's pacing (held shots, music fading in and rising, not cut to the beat) comes from the stored note feedback_film_music_fades_in_and_builds, which records the author rejecting beat-cut montages on another film. The no-labels and straight-match-cut rules agree with the stored notes feedback_no_onscreen_labels and feedback_film_transitions_no_black. Nothing new needs saving.
