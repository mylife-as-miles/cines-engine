# Brain Dose Shorts 01-03: sound credits

| What | Source | Licence / terms | Requests |
|---|---|---|---|
| Narration | Gemini TTS `gemini-3.8-flash-tts`, voice Quiet Essayist (US) `voice_6hu17124neiz`, as on Ep01 | Google generative AI terms | 96 of the 102 approved. 26 lines × 3 takes = 78, plus one retake round for the 6 flagged lines × 3 = 18. Every request is in the ledger `vo/takes/requests.jsonl`; the picks and checks are in `vo/check.json` |
| Music | Ep01's paid score, reused (Lyria 3.5, watermarked with SynthID): E2 and E1 in Short 01, R4 in Short 02, R2 in Short 03 (the author's choice). Their record is in `../ep01/audio/score/sources.json` | Google generative AI terms | No new request. R6 stays unspent |
| Unused alternate score for Short 03 (`short03/audio/score/short03_score.flac`; the alternate mix `short03/out/short03_alt_score_clean.mp4`, not delivered) | Made here in code: a note list on the film's clock (`tools/score_short03.py`), rendered from earshot's local note designs (thumb piano, xylophone, wood block, plucked bass) with a small room reverb. Picked from 4 candidates with earshot's forced choice (`gen/score_s03/rank.json`, gitignored). The note list is in `short03/audio/score/score_events.json` | made here | none |
| Heels (`heel_1`, `heel_2`, Ep01's) | Freesound 118984, "female-foot-run-walk-marble.wav", by ragamuffin (preview cut) | CC0 1.0 | none |
| Lid bounce (`bounce`, Ep01's) | Freesound 364740, "open-cardboard-box-compartment.wav", by newagesoup (preview cut) | CC0 1.0 | none |
| 22 new effects in `sfx/`. Short 01: the paper unroll (two takes), the key, the glass lift, the case landing, the glass tap, the cloth whip and the shoes set down. Short 02: the birdsong, the descending cloud, the phone ring, the book opening and the book landing. Short 03: the clock tick and tick-tock, the pupil slip, the scurry, the zip back, the card shuffle, the filing drawer, the office tone and the speech-bubble snap | earshot `make` (local procedural designs; no network, no paid generation). Five are layered in code from earshot sounds or Ep01's own designs (`tools/foley_shorts.py`, `L()`). Each one was picked from 3-15 candidates with earshot's CLAP ranking (`gen/rank.json`, gitignored). Each pick has its recipe, score and reason in `sfx/plan.json` | made here | none |
| 40 more of Ep01's effects, reused by reference and not copied (`../ep01/audio/sfx`). They include the stamp, slam and paper slaps; the cards, pat and pen; the zip and tissue; the laces, bow, bench creak, steps and hat; the dome and clink; the room tone and hall hush; the teacup, sip, thunk, laundry, flutter, paper slide, calendar pop, deflate and buzz; the soft whoosh, ticks and page flip; the cork squeak, the trolley bump (a rattle) and three plucked notes. Each is listed in `sfx/plan.json` with `reused_from` and what it is for here | earshot `make`, as credited in `../ep01/audio/CREDITS.md` | made here | none |

The phone ring is an earshot design, a plain electronic ring: no real phone's or app's tone. No recording was downloaded
for the Shorts. The only CC0 recordings are Ep01's heels and bounce.

Local models (no network, nothing paid):
- Whisper large-v3-turbo for the word checks;
- wav2vec2-base-960h for word timing;
- earshot for ranking and the listening checks.

The tools are `tools/vo_shorts.py`, `foley_shorts.py`, `score_short03.py` and `mix_shorts.py`. They import Ep01's (`../ep01/tools`) and
`pop-test/tools/` (vo, build_mix, brain_mix).
