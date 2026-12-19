# FOOTHOLD · KNOCK TWICE part 1: sound credits

These are the sources of every sound in `MW_part1_mix.wav` (takes A and B joined, 1:30). Nothing was paid for.
- Which sound plays where, and from which take and seed: `CUES.md`.
- Each Stable Audio prompt and seed: `sfx_plan.json`.
- What earshot heard on each one: `check.json`.

Every row's status is "candidate": delivered to the mix and not yet approved by the author. All rows were checked on 2026-12-19.

| Sound | Source | Terms | Attribution | Commercial use | Modified |
| --- | --- | --- | --- | --- | --- |
| Effects: 28 Stable Audio takes, 25 first takes and the retakes `hatch_knock_b` s1101, `knuckle_tap_b` s1111 and `tram_far_b` s1241; seeds in `sfx_plan.json` | generated locally | Stability AI Community License | Stable Audio 3.0 Small SFX (Stability AI) | yes, while annual revenue is under USD 1M | cut to the hit, some slowed (0.8–0.94) or sped (1.1), high-passed at 25 Hz, some low-passed, two stacked (`stab`, `pebbles`), levelled |
| Wind, grass, far city and air beds | made in code (`build_mix.py`, numpy, seeded) | original | none needed | yes | n/a |
| Sub-bass layers under the blast and the HIT (`blast_sub`, `hit_thump`) | made in code (numpy) | original | none needed | yes | n/a |
| The two spoken lines (LUCY 聞こえたよ, GAKU まだ立つ気か) | take A's own audio (Kling 4.5 Preview), separated with Demucs htdemucs_ft | the video's own sound, under the terms the take was made under | none | as for the video | vocal stem only, two windows with 40/120 ms fades, levelled |

## Sources and licences

**Stable Audio 3.0 Small SFX** (Stability AI)
- Weights: the q8_0 GGUF (`stable-audio-3-small-sfx-q8_0.gguf`).
- Run locally on CPU with audio.cpp (Apache-2.0, github.com/0xShug0/audio.cpp): 8 steps, guidance 1.0, `--threads 2`.
- The output is under the **Stability AI Community License** (https://stability.ai/license). It is free for commercial use while annual revenue is under USD 1M; above that an Enterprise licence is needed.
- No key, no credits.

**Original synthesis** in `build_mix.py` (numpy/scipy)
- No third-party material; it belongs to the production.

**Demucs** htdemucs_ft (MIT, github.com/facebookresearch/demucs; demucs 4.1.0)
- Used to separate take A's dialogue from the rest of that take's audio.
- Only the vocal stem inside the two line windows is used. The takes' other audio (music, effects, ambience, breaths) is not in the mix.

**earshot** (MIT, github.com/Leonxlnx/earshot)
- Used only to check the sounds and measure the mix.
- No earshot catalogue design is in this mix.

Do not put credits in the picture unless the author asks (sound.md section 10). The MIT and Stability AI terms ask for no on-screen credit.
