# TWELVE

*TWELVE*, written and directed by Osita Miles. A dark Christmas thriller told as one continuous shot, from the author's screenplay (`docs/TWELVE_Screenplay_Draft3.pdf`): five 30-second takes, made on 30 November and 1 December 2026 for Contra's "4K for Seedance 2.5" challenge. CapCut presents; a Cines Production, in association with Contra. Completed on 1 December 2026 ("Note completed and left for modification in future").

## Watch

The takes and review cuts are in the ignored `out/` (`out/takes/drafts/`, `out/review/`). The full film with the credits over the last picture was rendered on 5 December: `out/review/TWELVE_full_4k.mp4`, 2:37.3 (2 s of black, the five takes, the credits over take 6's five rings, 7 s of black), 3840×1646 at 24 fps (3,776 frames), −20.1 LUFS, true peak −1.0 dBTP, 380 MiB. To render it again, render the score, then the film (the score renderer needs `soundfile`; in a fresh container the earshot virtualenv's Python has it):

```
python tools/score_compose.py && python tools/score_render.py audio/score/score_events.json <score.wav>
python tools/assemble_film.py edit/cut_fallback.json out/review/TWELVE_full_4k.mp4 --score <score.wav>
```

`STATUS.md` lists every take, what is left open and what was spent.

## How it is built

- **The bible** (`design/BIBLE.md`, `design/DECISIONS.md`, `design/VOICE_BIBLE.md`):
  - *Athena* for the police part, *Get Out* for Daniel's, *Prisoners* for all the light;
  - light belongs to the location;
  - red belongs to the boxes and nothing else.
- **References**: casting stills, character sheets, crowds, props and places, one candidate each (`design/REFERENCES.md`, `prompts/refs/`, `refs/`).
- **Prompts**: six 30-second takes, `prompts/seq/S1.md` to `S6.md`, on the author's auteur template. The earlier twelve clip prompts `prompts/A.md` to `L.md` were never generated.
- **The takes**:
  - takes 1–3 are the author's CapCut takes, with MAGI-2 runs on takes 1 and 2;
  - take 4 was refused by the content filters and never made;
  - take 5 is MAGI-2;
  - take 6 is Seedance 2.5 720p on Higgsfield.
- **Free fixes** in `tools/`: the mark painted out, a card's numeral repainted, red drained, a MAGI-2 splice, and joins hidden in the white flash (`edit/JOINS.md`).
- **The grade**: one measured grade with four presets, `tools/look_grade.py --preset corridor|press|street|house --festive 0.30`.
- **The score**: written in code, `tools/score_compose.py` → `audio/score/score_events.json` → `tools/score_render.py`, with its sample bank and credits in `audio/score/bank/`.
- **Anna's phone line**: `tools/phone_voice.py`.

What this film taught: `.claude/skills/cines-engine/references/ai-film-twelve.md`.

## Credits

Every credit is Osita Miles. The score's sampled instruments are listed with their licences in `audio/score/bank/CREDITS.md`.

**For the video's description.** Two of the sample libraries are CC BY 3.0, which asks for credit where the film is published; the author keeps source credits off the picture, so they go in the description (settled 5 December). Paste with the film:

> Music samples: piano, Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0); double bass, organ and trumpet, tonejs-instruments by Nicholaus P. Brosowsky (CC BY 3.0), recorded by Versilian Studios; cello, upright piano and brass, VSCO 2 Community Edition by Versilian Studios (CC0).
