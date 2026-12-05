# The D-Word: Employee of Eternity

*The D-Word: Employee of Eternity*, written and directed by Osita Miles. An 8:44 adult office comedy in 2D cel animation, set on an office floor of Hell. Stan, a Level 9-B Manager, mistakes his colleagues' professional familiarity for companionship; when the work disappears, he finds that the people he has spent thousands of years with have whole lives he knows almost nothing about, and nobody notices anything is wrong with him. Made 1–2 December 2026, in association with Fairground AI TV, with free credits from CapCut.

## Watch

The current film is final v4, `out/cuts/D-WORD_final_v4_old-voices.mp4` (524.4 s, 1920×1080, 24 fps, −15.3 LUFS, peak −1.3 dBFS). It was sent to the author and is not in git (`out/` is ignored). Every version and what changed is in `STATUS.md`.

## How it is built

- **Paperwork first**: the author's treatment (`design/TREATMENT.md`), the bible with one painted light plan (`design/BIBLE.md`), the voice bible and the line book L01–L62 (`design/VOICE_BIBLE.md`), the fourteen-take plan (`design/TAKES.md`) and every choice with its reason (`design/DECISIONS.md`).
- **The cleaned references** in `refs/`: characters `C##`, places `E##`, props `P##`, the title art `X01`. The originals as sent are in `refs/sheets_as_sent/`.
- **One package per take** (`prompts/K01`–`K14`), written on the skill's 2D auteur template, with the StillsLab and FrameThrower frames studied for each cut (`design/REFERENCES_*.md`).
- **The picture**: the author made the fourteen takes in CapCut. The test, the intro, the title card and a few redrawn cuts were made on MAGI-2 (156.5 Higgsfield credits in all). Everything else is free code in `tools/`: the watermark removed, the cel pass on strict twos (`cel_look.py`), per-take fixes (`fix_k##.py`), splices (`splice_takes.py`), the end credits (`make_end_credits.py`) and assembly (`assemble_film.py edit/cut_final.json`).
- **The sound**:
  - the takes' own voices;
  - the Lyria theme on the intro;
  - the score written in code (`tools/score_compose.py`, played by TWELVE's sampler; `audio/score/SCORE.md`);
  - free stings (`audio/stings/`);
  - the announcer through a PA speaker made in code (`tools/pa_voice.py`);
  - the mix, with the music leading (`tools/shape_bed.py`, `tools/final_fast.py`).

  The re-voiced lines of v3 are kept in `audio/voices/new/` but are not used.

What this film taught, and how to make the next 2D film this way: `.claude/skills/cines-engine/references/ai-film-d-word.md`.

## Credits

Every credit is Osita Miles. In association with Fairground AI TV. Made with free credits from @CapCut. A Cines Production. The score's sampled instruments are credited in `../twelve/audio/score/bank/CREDITS.md`, and the stings use the FluidR3_GM soundfont (`audio/stings/STINGS.md`).

**For the video's description.** Two of the sample libraries are CC BY 3.0, which asks for credit where the film is published; the author keeps source credits off the picture, so they go in the description (settled 5 December). Paste with the film:

> Music samples: piano, Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0); double bass, tonejs-instruments by Nicholaus P. Brosowsky (CC BY 3.0), recorded by Versilian Studios; cello, VSCO 2 Community Edition by Versilian Studios (CC0). Stings played on the Fluid R3 GM soundfont by Frank Wen (MIT).

Cue A uses the piano and cello, cue B the piano, cello and double bass (`audio/score/cueA_events.json`, `cueB_events.json`).
