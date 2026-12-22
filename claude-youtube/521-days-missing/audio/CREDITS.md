# Where the film's sound comes from

| What | Made with | Licence |
|---|---|---|
| Narration | Kokoro, voice `am_michael`, on this machine (`audio/vo/tools/vo_kokoro.py`) | Apache 2.0 |
| Score | written for the film in `audio/tools/score_v2.py`, played by FluidSynth with MuseScore_General | MIT (sound font) |
| Rooms and places | Stable Audio 3.0 Small SFX, one take each (`audio/sfx/plan.json`) | Stability AI Community License (free under USD 1M a year) |
| Wide river, water from below the surface, the plunge, bubbles, a photo laid on a line | [earshot](https://github.com/Leonxlnx/earshot) (`stream/river`, `underwater/deep`, `water/plop 2`, `bubble/rise`, `paper/card`): rendered in code | MIT; the recordings it learned from are public domain (CC0), among them "Underwater" by Joseph Sardin and "Water Blop #2", both from BigSoundBank |
| Tiles, taps, threads, pencil, stone | made in code for the film (`audio/tools/foley.py`) | ours |

No audio file is in the repository. Each script makes its own again from the plan next to it: `audio/sfx/plan.json`, `audio/foley_v2.json`, `audio/cues_v2.json`.
