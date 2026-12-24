# Sound plan and local effects

*Helper report, 2026-11-27 20:29 UTC*

I planned the whole film's sound on the script's clock, wrote the score plan without generating any music, and made all 36 effects and beds locally. 24 of them pass earshot's check; 12 are usable but should be heard by a person first. Nothing was committed, and nothing paid was run.

**Plan** (`audio/`)
- **`SOUND_PLAN.md` and `cues.json`**: 26 effect placements using 16 sounds, 62 bed spans over 19 beds plus the drone, and 27 silences and drops (never more than 88 s apart).
  - **Timing**: every item has a time, its chapter, its direction row (e.g. `04.03`) and an offset from that row. `audio/tools/retime.py` moves everything when the edit gives the rows real times. The narration agent's `lines.json` can supply those times before the edit exists.
  - **Timing estimates**: chapters 1 to 9 give only a start time, so I placed their rows by the length of their lines at the script's pace.
  - **Script conflict**: the cold open's heading says it ends at 1:30, but its own rows put the title at 1:37 plus a 4 s decay. I followed the rows, so chapter 1 starts at 1:42. The edit decides.
  - **Levels**: effects sit 11 to 24 dB under the voice. The one low impact is heard at 1:10 and 7:30, tuned to D; nothing at "life".
  - **The loudest moment**: 6.5 s of total silence on the empty chair at 10:48. No score, room tone or clock, only an inaudible air floor.
- **`score_plan.json` and `SCORE.md`**: three main ideas (a pulse, a four-note phrase, a drone), a key map in D minor with F major warmth in chapters 1–2, the arc you described, and 15 placements. Each placement has start/end, level, purpose and a ready Lyria prompt. Music enters from nothing and rises, never cut to the beat (the author's standing preference, from memory).
  - **Not generated.** It waits on the author's "go", and this machine also has no Gemini key.
  - **Cost**: 9 planned Lyria generations, about **USD 0.72**. The ceiling is **USD 1.44** with 3 optional generations and 6 retakes. This uses sound.md's figure of about USD 0.08 each, not re-quoted today.

**Tools**
- earshot and audio.cpp are set up as sound.md section 1 says. Two differences:
  - earshot needed the `listen,measure,images` extras on top of `[mcp]`, otherwise match and rank don't work.
  - The Stable Audio weights downloaded without a token and sit in `audio.cpp/models`.
- The build took about 55 minutes and Stable Audio took 2 to 4 minutes per 25 s bed, because other agents had the machine at a load of 25 to 37.

**The sounds** (`audio/sfx/<id>.wav` and `INDEX.md`; `provenance.json` records every take, prompt, seed, verdict and measurement)
- **Sources**: two to nine takes each, from Stable Audio, earshot's catalogue, recipes and coded sound bank, or numpy synthesis. Each was checked with earshot match and rank and measured with earshot measure.
- **Format**: 48 kHz 24-bit. Effects peak at −1 dBFS and no higher than −1 dBTP; beds are seamless loops of 22.7 to 26 s at −24 LUFS.
- **No speech**: every chosen sound scores 0.00 for speech in earshot's tagger.
  - Stable Audio kept putting voices into the terminal, street and market, and the earshot city recordings contain speech. So the terminal, Hong Kong street, hearing room and courtroom are built from speech-free earshot parts.
  - The tannoy is a chime plus random vowel shapes made from noise and a buzz, muffled to about 600–1100 Hz. It cannot form a word.
- **Judgement calls**, each with its reason in the index:
  - The impact was switched to a take that falls from A to D, so it sits in the score's key.
  - Two door-like thumps were patched out of the inspection room loop.
  - Loud events were evened out in the baggage belt, Chicago and the market.
  - The evidence room was picked by judgement over Stable Audio takes that came out as a car-like rumble.
- **Need a person's ear (12)**: the terminal hall, check-in belt, inspection room, fluorescent hum, hotel room, phone line, evidence room, near tannoy, zip, mail chime, keys and boarding chime. Most lose earshot's forced choice to a near-synonym (e.g. a doorbell, radio static).
- **Licences**: earshot sounds need no credit; Stable Audio needs a credit under its Community License (free under USD 1M revenue); numpy sounds are original.

**Waiting**
- **On the author**: the score (Lyria, plus a Gemini key) and the ear checks listed in the plan.
- **On other work**: the mix, which needs the narration and the score.

**Things to know**
- `audio/sfx` is 146 MB of WAV. Another session's snapshot commit (0457307) already holds an earlier partial set of 23 files. sound.md says to commit chosen sounds as FLAC.
- The tools and recipes are copied to `audio/tools/sfx_make/`, so any sound can be remade. Raw takes stay in my scratch folder.
- Lessons worth adding to sound.md:
  - earshot's install needs the `listen` extra.
  - Stable Audio adds voices to ambiences of crowded places.
  - Beds stored at −24 LUFS can't pass a "near silent" description.

Files are in `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/audio/`:
- `SOUND_PLAN.md`
- `cues.json`
- `SCORE.md`
- `score_plan.json`
- `sfx/INDEX.md`
- `sfx/provenance.json`
- `tools/retime.py`
- `tools/sfx_make/`
