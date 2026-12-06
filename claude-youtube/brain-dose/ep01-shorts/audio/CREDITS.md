# Brain Dose Shorts 01-03: sound credits

| What | Source | Licence / terms | Requests |
|---|---|---|---|
| Narration | Gemini TTS `gemini-3.8-flash-tts`, voice Quiet Essayist (US) `voice_6hu17124neiz`, as on Ep01 | Google generative AI terms | Not recorded yet: none sent. The budget is 102 across the three Shorts: 26 lines × 3 takes, plus a retake round of at most 8 lines × 3. The ledger will be `vo/takes/requests.jsonl` |
| Music | Ep01's paid score, reused: Lyria 3.5 takes E1, E2, R2 and R4 as proposed (watermarked with SynthID). Their record is in `../ep01/audio/score/sources.json` | Google generative AI terms | No new request. R6 stays unspent |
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

The tools are `tools/vo_shorts.py`, `foley_shorts.py` and `mix_shorts.py`. They import Ep01's (`../ep01/tools`) and
`pop-test/tools/` (vo, build_mix, brain_mix).
