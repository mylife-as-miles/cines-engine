# Ep01 sound credits

| What | Source | Licence / terms | Requests |
|---|---|---|---|
| Narration | Gemini TTS `gemini-3.8-flash-tts`, voice Quiet Essayist (US) `voice_6hu17124neiz` | Google generative AI terms | 416 in all; ledger `vo/takes/requests.jsonl`. The pilot used 33: 30 takes, plus 3 for M2 re-voiced. Sections 3-18 used 383: 58 lines × 6 takes, 9 restyled lines × 3 takes, and 8 pace tests |
| Music E1 (museum), E2 (wardrobe); R1 (dinner), R2 (inquiry), R3 (café), R4 (cloud), R5 (hall) | Lyria 3.5 (watermarked with SynthID) | Google generative AI terms | 7 of the 8 authorised (2 for the pilot, 6 for the episode). R6 is held back for one retake and is unspent. The ledger is `score/requests.json`. Each request, its prompt hash, its result and its check are in `score/sources.json`; the prompts are in `score_plan.json` |
| Heels and steps (`sfx/heel_1`, `heel_2`) | Freesound 118984, "female-foot-run-walk-marble.wav", by ragamuffin (preview cut) | CC0 1.0 | none |
| Box snap and lid settle (`sfx/box`, `settle`) | Freesound 711721, "SFXBox_EXT_Box Opens and Closes2_Group15_OWSFX", by MulisaNdou (two preview cuts) | CC0 1.0 | none |
| Lid bounce (`sfx/bounce`) | Freesound 364740, "open-cardboard-box-compartment.wav", by newagesoup (preview cut) | CC0 1.0 | none |
| Switch, fold, cards, hook, museum hush, bedroom tone; revision 2: pop-up cards, confetti, tablecloth, table slide, calendar loom and zip, sock steps, shoe pulled on, salute | earshot `make` (local procedural designs; no network, no paid generation) | made here | none |
| Episode (acts 2-5): 63 effects. They include the cork, pour, clinks, chair, fork and pea; the drill, hammer, thunk, flutter, stamps, trolley, bump, dome and icing; the café and shop bells, pops, ticks, shudder, scrape, tumble, page flips and whooshes; the phone buzz, laundry, groceries, paper slaps, plate, pen, sip, pats, tea pour, teacup and the swinging page; the deflate, lid and tissue, bench creak, laces, bow, shoe and street steps, scuff, hat and glint; fix round v2 adds the slam under NOT TODAY. Also the ambiences (dinner room, café, street) and the spiral's ten plucked notes (`sfx/pluck_*`) | earshot `make` (local procedural designs; no network, no paid generation). Each sound was picked from 2-5 candidates with earshot's CLAP ranking (`tools/foley_ep01.py`, `gen/rank.json`). Each pick, its recipe and its score are in `sfx/plan.json` | made here | none |

Some downloads were auditioned and not used: Freesound 495914 (WilliamJMeyer), 443043 (AmberdeMeillon) and 452532
(derekdincer), all CC0. Each source is recorded in `sfx/sources.json` with its page, its
licence as listed on the day and the SHA-256 of the preview.

The episode reuses the pilot's CC0 heels, box, settle and bounce: the guard's steps, the lid snap in section 17 and the shoebox.
No new recording was downloaded for acts 2-5. The ambiences are earshot designs, and the museum hush and bedroom tone are the
pilot's.

Local models (no network, nothing paid):
- Whisper large-v3-turbo for the word checks;
- wav2vec2-base-960h for word timing;
- earshot for ranking and the listening checks.

Mixing code is in `tools/` and reuses `pop-test/tools/` (build_mix, brain_mix, vo, lyria, score_check, fetch_cc0).
