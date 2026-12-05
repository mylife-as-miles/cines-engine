# Credits: the sound of How We Make Films with Claude

- **Narration:** the script of this video, read by Google Gemini TTS (gemini-3.8-flash-tts), voice Leda
  (`tools/narrate_gemini.py`; `audio/vo/lines.json`).
- **Music:** five takes generated with Google Lyria 3.5 for this series (I Told One Person), reused here with no new
  generation; SynthID-watermarked. Prompts in `audio/score_plan.json`. Moved into E-flat major with rubberband (via ffmpeg).
- **Effects:** the series library, `audio/sfx/` (source and licence of every file in `audio/sfx/plan.json`;
  `audio/README_series.md`): sounds made in code for the series (`tools/synth_sfx.py`, no licence needed); earshot renders
  (github.com/Leonxlnx/earshot, MIT; learned from public-domain recordings, free for any use); Stable Audio 3.0 Small,
  generated locally (Stability AI Community License: free while annual revenue is under USD 1M); CC0 recordings from
  Freesound via One Too Many's library, e.g. the stamps ("Stamp.wav" by abstraktgeneriert, freesound.org/people/
  abstraktgeneriert/sounds/213003; "Stamp" by kermite607, sounds/362624) and the card lands ("Cards Sounds" by uEffects,
  sounds/208790).
- **The films' own sound:** the author's films. The D-Word (Osita Miles; `ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4`
  and `D-WORD_voices_before_after.mp4`): its CapCut takes' voices and sound, as the film has them. The Weight of Heaven
  (Osita Miles): picture only, except the cold open, where its own made sound plays: the bell made in code and its
  cathedral air (`out/edits/stems_v9/`), and the fleet scene's made sound (`out/edits/Q14_effects.wav`: the film's own
  sounds and its local Stable Audio; `ai-film/the-weight-of-heaven/audio/CREDITS.md`). Its Lyria song and string theme are
  never heard. Crownfall's music and the Blender film's sound are not played.
- **Tools:** earshot (MIT) for listening checks; ffmpeg; librosa (beat tracking).

## The effects played (version 1, from out/mix/report.json: each file, the times it plays, its source and licence)

| Sound | Times | Source | Licence |
|---|---|---|---|
| `boing` | 1 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `camera_shutter` | 3 | Stable Audio 3.0 Small SFX (q8_0 GGUF via audio.cpp), generated locally in this production | Stability AI Community License |
| `card_land_1` | 18 | otm/card_slap1: "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/ | CC0 |
| `card_land_2` | 17 | otm/card_slap2: "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/ | CC0 |
| `card_land_3` | 9 | otm/card_slap3: "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/ | CC0 |
| `chairs` | 1 | otm/chair2: "Chair Scrape mp3" by ME_Studios_Official, https://freesound.org/people/ME_Studios_Official/sounds/656682/ | CC0 |
| `chalk` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `chalk_stroke` | 12 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `chalk_x` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `clap` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `click` | 46 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `clock_spin` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `cloud` | 1 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `coin_drop` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `crumple` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `dim` | 2 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `ding` | 20 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `door_pop` | 4 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `drawer_open` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `engine_idle` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `fade_shimmer` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `feature_chime` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `flip` | 8 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `found` | 4 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `glitch` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `grow` | 1 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `ka_ching` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `key_turn` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `lid_creak` | 3 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `lock` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `meter_1` | 4 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `meter_2` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `meter_3` | 3 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `mirror_shimmer` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `notif_flood` | 1 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `notify` | 1 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `page_flip` | 30 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `paper_flurry` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `paper_tear` | 3 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `pile_topple` | 2 | Stable Audio 3.0 Small SFX (q8_0 GGUF via audio.cpp), generated locally in this production | Stability AI Community License |
| `pop` | 2 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `pop_2` | 2 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `pop_3` | 1 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `power_down` | 4 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `receipt` | 5 | otm/tear: "Sharp and quick teabag paper envelope rip 1" by FOSSarts, https://freesound.org/people/FOSSarts/sounds/740171/ | CC0 |
| `receive` | 1 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `sad_note` | 3 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `send` | 2 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `silent_click` | 12 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `spotlight` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `stage_1` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `stamp` | 7 | otm/stamp1: "Stamp.wav" by abstraktgeneriert, https://freesound.org/people/abstraktgeneriert/sounds/213003/ | CC0 |
| `stamp_yes` | 4 | otm/stamp2: "Stamp" by kermite607, https://freesound.org/people/kermite607/sounds/362624/ | CC0 |
| `step_1` | 2 | otm/step1 (as footsteps) | CC0 |
| `step_2` | 2 | otm/step2 (as footsteps) | CC0 |
| `step_3` | 2 | otm/step3 (as footsteps) | CC0 |
| `step_4` | 2 | otm/step4 (as footsteps) | CC0 |
| `thud` | 12 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `toggle_on` | 5 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `typing` | 17 | Stable Audio 3.0 Small SFX (q8_0 GGUF via audio.cpp), generated locally in this production | Stability AI Community License |
| `unroll` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `vault_clunk` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `warm_chord` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `whoosh` | 12 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `whoosh_2` | 7 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
| `wrong` | 9 | synth (tools/synth_sfx.py) | made in code for the series (no licence needed) |
