# Credits: the sound of How I Made One More Christmas

- **Narration:** the script of this video (`design/script_src.py`), read by Google Gemini TTS (gemini-3.8-flash-tts), voice
  Leda (`tools/narrate_gemini.py`; `audio/vo/lines.json`). Two clauses were cut from the reading afterwards, in its pauses,
  because they were not true (`cut` in `audio/vo/script.json`); no line was voiced twice.
- **Music:** written in code for this video (`tools/score_bed.py`, numpy: celesta, plucked strings, a string pad, bass, an
  FFT reverb), in the way the film's own score was written (`ai-film/one-more-christmas/tools/score_beat1.py`), with its
  turns pinned to the narration's words. No generated music.
- **The film's own sound:** *One More Christmas* (Osita Miles), its CapCut takes' sound and its score in code, as the film
  has them: the cold open, the chase stopping dead and the gift landing (C08), and the theme's last notes on the golden
  window (C09). The clips: `out/media/film/OMC_full_90s.mp4` (`tools/media/omc.sh`).
- **Effects:** the series library, `audio/sfx/` (source and licence of every file in `audio/sfx/plan.json`): sounds made in
  code for the series (`tools/synth_sfx.py`, no licence needed); earshot renders (github.com/Leonxlnx/earshot, MIT;
  learned from public-domain recordings, free for any use); Stable Audio 3.0 Small, generated locally (Stability AI
  Community License); CC0 recordings from Freesound.
- **Tools:** ffmpeg; librosa and Whisper small.en (word times); earshot.

## The effects played (from out/cuesheet.json: each file, the times it plays, its source and licence)

| Sound | Times | Source | Licence |
|---|---|---|---|
| `card_land_1` | 10 | otm/card_slap1: "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/ | CC0 |
| `card_land_2` | 9 | otm/card_slap2: "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/ | CC0 |
| `card_land_3` | 4 | otm/card_slap3: "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/ | CC0 |
| `chalk` | 4 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `chalk_stroke` | 4 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `click` | 6 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `clock_spin` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `clock_tick` | 3 | otm/tick1, tock1: "Clock_Tick_Tock_Loop.wav" by michael_grinnell, https://freesound.org/people/michael_grinnell/sounds/464402/ | CC0 |
| `ding` | 2 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `grow` | 5 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `lock` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `page_flip` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `paper_flurry` | 2 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `paper_tear` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `pop` | 3 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `pop_2` | 1 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `pop_3` | 0 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `send` | 1 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `stamp` | 2 | otm/stamp1: "Stamp.wav" by abstraktgeneriert, https://freesound.org/people/abstraktgeneriert/sounds/213003/ | CC0 |
| `stamp_yes` | 1 | otm/stamp2: "Stamp" by kermite607, https://freesound.org/people/kermite607/sounds/362624/ | CC0 |
| `step_1` | 1 | otm/step1 (as footsteps) | CC0 |
| `step_2` | 1 | otm/step2 (as footsteps) | CC0 |
| `step_3` | 1 | otm/step3 (as footsteps) | CC0 |
| `step_4` | 1 | otm/step4 (as footsteps) | CC0 |
| `toggle_on` | 1 | earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings | free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain) |
| `typing` | 1 | Stable Audio 3.0 Small SFX (q8_0 GGUF via audio.cpp), generated locally in this production | Stability AI Community License |
| `whoosh` | 2 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `whoosh_2` | 2 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
| `wrong` | 2 | synth (tools/synth_sfx.py) | made for this video (no licence needed) |
