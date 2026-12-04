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
  sounds/208790). The list of the files actually played is written from out/mix/report.json once the effects are in.
- **The films' own sound:** the author's films. The D-Word (Osita Miles; `ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4`
  and `D-WORD_voices_before_after.mp4`): its CapCut takes' voices and sound, as the film has them. The Weight of Heaven
  (Osita Miles): picture only, except the cold open, where its own made sound plays: the bell made in code and its
  cathedral air (`out/edits/stems_v9/`), and the fleet scene's made sound (`out/edits/Q14_effects.wav`: the film's own
  sounds and its local Stable Audio; `ai-film/the-weight-of-heaven/audio/CREDITS.md`). Its Lyria song and string theme are
  never heard. Crownfall's music and the Blender film's sound are not played.
- **Tools:** earshot (MIT) for listening checks; ffmpeg; librosa (beat tracking).
